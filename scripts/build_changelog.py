#!/usr/bin/env python3
"""Build a changelog of the public Webex OpenAPI specs.

Walks every upstream commit of github.com/webex/webex-openapi-specs since the
last processed one, compares each changed spec file with oasdiff (technical
changes) and with a small description walker (documentation text changes),
and writes:

  data/entries/YYYY/<date>_<time>_<sha7>.json   one file per upstream commit
  changelog/YYYY-MM.md                          full monthly changelog
  CHANGELOG.md                                  last 30 days + month index
  data/state.json                               last processed upstream commit

Excluded areas (see config.json) are removed from the specs before comparing,
so they never show up anywhere.

Usage:
  python3 scripts/build_changelog.py              # process new upstream commits
  python3 scripts/build_changelog.py --rebuild    # start again from the baseline
  python3 scripts/build_changelog.py --render-only
  python3 scripts/build_changelog.py --limit 5    # process at most 5 commits
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
CACHE = ROOT / ".cache"
UPSTREAM = CACHE / "upstream"
DATA = ROOT / "data"
ENTRIES = DATA / "entries"
STATE = DATA / "state.json"
MONTHS = ROOT / "changelog"

HTTP_METHODS = {"get", "put", "post", "delete", "patch", "head", "options", "trace"}
TAG_RE = re.compile(CONFIG["exclude_tags_regex"])
PATH_RE = re.compile(CONFIG["exclude_paths_regex"])
SCHEMA_RE = re.compile(CONFIG["exclude_schemas_regex"])
LEVELS = {3: "breaking", 2: "warning", 1: "info"}
ADDED_IDS = {"endpoint-added"}
DEPRECATED_PREFIX = "endpoint-deprecated"
REMOVED_PREFIXES = ("api-path-removed", "api-removed")
BULK_THRESHOLD = 5
SKIP_WALK_KEYS ={"example", "examples", "enum", "default", "x-examples"}


# --------------------------------------------------------------------------- git

def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(UPSTREAM), *args],
        check=True, capture_output=True, text=True,
    ).stdout


def update_upstream() -> str:
    if not (UPSTREAM / ".git").exists():
        CACHE.mkdir(exist_ok=True)
        subprocess.run(["git", "clone", "--quiet", CONFIG["upstream_repo"], str(UPSTREAM)], check=True)
    else:
        git("fetch", "--quiet", "origin")
    git("remote", "set-head", "origin", "--auto")
    return git("rev-parse", "origin/HEAD").strip()


def commit_info(sha: str) -> tuple[str, str]:
    out = git("show", "-s", "--format=%cI%n%s", sha).splitlines()
    when = dt.datetime.fromisoformat(out[0]).astimezone(dt.timezone.utc)
    return when.strftime("%Y-%m-%dT%H:%M:%SZ"), (out[1] if len(out) > 1 else "")


def changed_files(old: str, new: str) -> list[tuple[str, str | None, str | None]]:
    """Return (status, old_name, new_name) for spec files changed between two commits."""
    out = git("diff", "--name-status", "--no-renames", old, new, "--", CONFIG["spec_dir"])
    result = []
    for line in out.splitlines():
        status, path = line.split("\t", 1)
        name = Path(path).name
        if not name.endswith(".json") or name in CONFIG["exclude_files"]:
            continue
        s = status[0]
        result.append((s, None if s == "A" else name, None if s == "D" else name))
    return result


# --------------------------------------------------------------------------- spec handling

def find_refs(node, out: set) -> None:
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str) and ref.startswith("#/components/"):
            parts = ref.split("/")
            if len(parts) >= 4:
                out.add((parts[2], parts[3].replace("~1", "/").replace("~0", "~")))
        for v in node.values():
            find_refs(v, out)
    elif isinstance(node, list):
        for v in node:
            find_refs(v, out)


def reachable(roots: list, components: dict) -> set:
    """All components referenced, directly or indirectly, from the given nodes."""
    seen: set = set()
    todo: set = set()
    for r in roots:
        find_refs(r, todo)
    while todo:
        key = todo.pop()
        if key in seen:
            continue
        seen.add(key)
        new: set = set()
        find_refs((components.get(key[0]) or {}).get(key[1]), new)
        todo |= new - seen
    return seen


def filter_spec(spec: dict) -> tuple[dict, set]:
    """Remove excluded paths, operations and tags in place.

    Returns the spec and the components used only by excluded operations, so
    their documentation changes can be left out as well.
    """
    paths = spec.get("paths") or {}
    removed: list = []
    for p in list(paths):
        item = paths[p]
        if not isinstance(item, dict):
            del paths[p]
            continue
        if PATH_RE.search(p):
            removed.append(paths.pop(p))
            continue
        for m in [k for k in item if k in HTTP_METHODS]:
            tags = (item[m] or {}).get("tags") or []
            if any(TAG_RE.search(t) for t in tags if isinstance(t, str)):
                removed.append(item.pop(m))
        if not any(k in HTTP_METHODS for k in item):
            del paths[p]
    if isinstance(spec.get("tags"), list):
        spec["tags"] = [t for t in spec["tags"] if not TAG_RE.search(str(t.get("name", "")))]
    comps = spec.get("components") or {}
    kept_roots = [paths, spec.get("webhooks") or {}]
    exclusive = reachable(removed, comps) - reachable(kept_roots, comps)
    return spec, exclusive


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def walk_descriptions(node, parts: list[str], out: dict, group: str, parent_key: str = "") -> None:
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("description", "summary") and isinstance(v, str):
                out[(group, tuple(parts + [k]))] = norm(v)
            elif k in SKIP_WALK_KEYS or k.startswith("x-"):
                continue
            elif isinstance(v, (dict, list)):
                walk_descriptions(v, parts + [k], out, group, k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            key = str(i)
            if parent_key == "parameters" and isinstance(v, dict) and v.get("name"):
                key = f"{v.get('in', '')}:{v['name']}"
            walk_descriptions(v, parts + [key], out, group, "")


def collect_descriptions(spec: dict, skip: set) -> tuple[dict, set]:
    out: dict = {}
    groups: set = set()
    for p, item in (spec.get("paths") or {}).items():
        for k, v in item.items():
            if k in HTTP_METHODS:
                g = f"`{k.upper()} {p}`"
                groups.add(g)
                walk_descriptions(v, [], out, g)
            elif k == "parameters":
                g = f"`{p}` (all methods)"
                groups.add(g)
                walk_descriptions({k: v}, [], out, g)
    comps = spec.get("components") or {}
    for section, items in comps.items():
        if not isinstance(items, dict):
            continue
        for name, obj in items.items():
            if SCHEMA_RE.search(name) or (section, name) in skip:
                continue
            g = f"{section} `{name}`" if section != "schemas" else f"schema `{name}`"
            groups.add(g)
            walk_descriptions(obj, [], out, g)
    for t in spec.get("tags") or []:
        if isinstance(t, dict) and isinstance(t.get("description"), str):
            g = f"tag `{t.get('name')}`"
            groups.add(g)
            out[(g, ("description",))] = norm(t["description"])
    info = spec.get("info") or {}
    for k in ("description", "summary"):
        if isinstance(info.get(k), str):
            groups.add("API overview")
            out[("API overview", (k,))] = norm(info[k])
    return out, groups


def label_for(parts: tuple) -> str:
    """Turn a description pointer into a readable location."""
    bits: list[str] = []
    field: list[str] = []
    i = 0
    while i < len(parts):
        p = parts[i]
        nxt = parts[i + 1] if i + 1 < len(parts) else None
        if p == "parameters" and nxt is not None:
            loc, _, name = nxt.partition(":")
            bits.append(f"parameter `{name}` ({loc})" if name else f"parameter #{nxt}")
            i += 2
            continue
        if p == "requestBody":
            bits.append("request body")
        elif p == "responses" and nxt is not None:
            bits.append(f"response {nxt}")
            i += 2
            continue
        elif p == "properties" and nxt is not None:
            field.append(nxt)
            i += 2
            continue
        elif p == "items":
            if field:
                field[-1] += "[]"
        elif p in ("content",) and nxt is not None:
            i += 2
            continue
        elif p in ("description", "summary") and i == len(parts) - 1:
            pass
        i += 1
    if field:
        bits.append(f"field `{'.'.join(field)}`")
    kind = parts[-1] if parts else "description"
    return (" › ".join(bits) + f" {kind}") if bits else kind


def word_diff(old: str, new: str, limit: int) -> str:
    a = re.findall(r"\S+|\s+", old)
    b = re.findall(r"\S+|\s+", new)
    out: list[str] = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            chunk = a[i1:i2]
            if len(chunk) > 14:
                chunk = chunk[:6] + [" … "] + chunk[-6:]
            out.append("".join(chunk))
        else:
            if i2 > i1:
                out.append(f"~~{''.join(a[i1:i2]).strip()}~~ ")
            if j2 > j1:
                out.append(f"**{''.join(b[j1:j2]).strip()}** ")
    return truncate(norm("".join(out)), limit)


def truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    text = text[:limit].rstrip()
    for marker in ("**", "~~"):  # close any emphasis cut in half
        if text.count(marker) % 2:
            text += marker
    return text + " …"


def esc(text: str) -> str:
    return html.escape(text, quote=False).replace("|", "\\|")


class SpecVersion:
    """A filtered spec at one upstream commit, with what we need from it."""

    def __init__(self, sha: str, name: str, tmpdir: Path):
        raw = git("show", f"{sha}:{CONFIG['spec_dir']}/{name}")
        spec, exclusive = filter_spec(json.loads(raw))
        self.title = (spec.get("info") or {}).get("title") or name
        self.path = tmpdir / f"{sha[:10]}-{name}"
        self.path.write_text(json.dumps(spec))
        self.desc, self.groups = collect_descriptions(spec, exclusive)
        self.summaries = {}
        for p, item in (spec.get("paths") or {}).items():
            for m, op in item.items():
                if m in HTTP_METHODS and isinstance(op, dict):
                    self.summaries[f"{m.upper()} {p}"] = op.get("summary") or ""
        self.endpoint_count = len(self.summaries)

    def drop(self) -> None:
        self.path.unlink(missing_ok=True)


def run_oasdiff(old: Path, new: Path) -> list[dict]:
    res = subprocess.run(
        ["oasdiff", "changelog", str(old), str(new), "--allow-external-refs=false",
         "--format", "json", "--level", "INFO"],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"oasdiff failed: {res.stderr.strip()[:500]}")
    return json.loads(res.stdout or "[]")


def loads(v: SpecVersion) -> bool:
    """Whether oasdiff can load this spec at all (e.g. no unresolvable $refs)."""
    try:
        run_oasdiff(v.path, v.path)
        return True
    except RuntimeError:
        return False


def empty_area(area: str, file: str, status: str, **extra) -> dict:
    return {"area": area, "file": file, "status": status, **extra, "endpoints_added": [],
            "endpoints_removed": [], "endpoints_deprecated": [], "changes": [],
            "descriptions": [], "descriptions_total": 0}


def compare(old: SpecVersion, new: SpecVersion) -> dict:
    area = {"area": new.title, "status": "modified", "endpoints_added": [],
            "endpoints_removed": [], "endpoints_deprecated": [], "changes": [],
            "descriptions": [], "descriptions_total": 0}
    for c in run_oasdiff(old.path, new.path):
        method, path = c.get("operation", ""), c.get("path", "")
        if path and PATH_RE.search(path):
            continue
        ep = f"{method} {path}".strip()
        cid = c.get("id", "")
        level = LEVELS.get(c.get("level"), "info")
        if cid in ADDED_IDS:
            area["endpoints_added"].append({"endpoint": ep, "summary": new.summaries.get(ep, "")})
        elif cid.startswith(REMOVED_PREFIXES):
            area["endpoints_removed"].append({"endpoint": ep, "summary": old.summaries.get(ep, ""),
                                              "deprecated_first": "with-deprecation" in cid})
        elif cid.startswith(DEPRECATED_PREFIX):
            area["endpoints_deprecated"].append({"endpoint": ep, "summary": new.summaries.get(ep, ""),
                                                 "text": c.get("text", "")})
        else:
            area["changes"].append({"level": level, "id": cid, "endpoint": ep, "text": c.get("text", "")})

    limit = CONFIG["snippet_chars"]
    descs = []
    for key in sorted(set(old.desc) | set(new.desc)):
        group, parts = key
        if group not in old.groups or group not in new.groups:
            continue  # whole endpoint/schema added or removed: reported above
        a, b = old.desc.get(key), new.desc.get(key)
        if a == b:
            continue
        kind = "changed" if a is not None and b is not None else ("added" if b is not None else "removed")
        snippet = word_diff(a or "", b or "", limit) if kind == "changed" else truncate(b or a or "", limit)
        descs.append({"where": group, "location": label_for(parts), "kind": kind, "snippet": snippet})
    area["descriptions_total"] = len(descs)
    area["descriptions"] = descs[: CONFIG["max_description_changes_per_area"]]
    return area


def is_empty(area: dict) -> bool:
    return not (area["endpoints_added"] or area["endpoints_removed"] or area["endpoints_deprecated"]
                or area["changes"] or area["descriptions_total"] or area["status"] != "modified")


def dedupe_across_areas(areas: list[dict]) -> None:
    """The same endpoint often lives in several spec files: report each change once."""
    seen: dict = {}
    for area in areas:
        for field, keyf in (("endpoints_added", lambda x: x["endpoint"]),
                            ("endpoints_removed", lambda x: x["endpoint"]),
                            ("endpoints_deprecated", lambda x: x["endpoint"]),
                            ("changes", lambda x: (x["endpoint"], x["id"], x["text"])),
                            ("descriptions", lambda x: (x["where"], x["location"], x["snippet"]))):
            kept = []
            for item in area.get(field, []):
                k = (field, keyf(item))
                if k in seen:
                    first = seen[k]
                    first.setdefault("also_in", [])
                    if area["area"] not in first["also_in"]:
                        first["also_in"].append(area["area"])
                    if field == "descriptions":
                        area["descriptions_total"] -= 1
                    continue
                seen[k] = item
                kept.append(item)
            area[field] = kept


# --------------------------------------------------------------------------- processing

def load_state() -> str:
    if STATE.exists():
        return json.loads(STATE.read_text())["last_commit"]
    return CONFIG["baseline_commit"]


def save_state(sha: str) -> None:
    DATA.mkdir(exist_ok=True)
    STATE.write_text(json.dumps({"last_commit": sha}, indent=2) + "\n")


def process(limit: int | None) -> int:
    head = update_upstream()
    last = load_state()
    commits = git("rev-list", "--reverse", "--topo-order", f"{last}..{head}", "--", CONFIG["spec_dir"]).split()
    if limit:
        commits = commits[:limit]
    print(f"{len(commits)} upstream commit(s) to process since {last[:7]}")
    if not commits:
        return 0

    tmp = Path(tempfile.mkdtemp(prefix="webex-changelog-"))
    cache: dict[str, SpecVersion] = {}

    def get_old(sha: str, name: str) -> SpecVersion:
        # Every commit touching a file is processed in order, so the cached
        # version of a file is always its content at the previous commit.
        v = cache.get(name)
        if v is None:
            v = SpecVersion(sha, name, tmp)
            cache[name] = v
        return v

    def get_new(sha: str, name: str) -> SpecVersion:
        v = SpecVersion(sha, name, tmp)
        cache[name] = v
        return v

    written = 0
    prev = last
    try:
        for n, sha in enumerate(commits, 1):
            t0 = time.time()
            when, msg = commit_info(sha)
            areas = []
            for status, old_name, new_name in changed_files(prev, sha):
                try:
                    if status == "A":
                        nv = get_new(sha, new_name)
                        areas.append({"area": nv.title, "file": new_name, "status": "added",
                                      "endpoint_count": nv.endpoint_count, "endpoints_added": [],
                                      "endpoints_removed": [], "endpoints_deprecated": [], "changes": [],
                                      "descriptions": [], "descriptions_total": 0})
                    elif status == "D":
                        ov = get_old(prev, old_name)
                        areas.append({"area": ov.title, "file": old_name, "status": "removed",
                                      "endpoint_count": ov.endpoint_count, "endpoints_added": [],
                                      "endpoints_removed": [], "endpoints_deprecated": [], "changes": [],
                                      "descriptions": [], "descriptions_total": 0})
                        cache.pop(old_name).drop()
                    else:
                        ov = get_old(prev, old_name)
                        nv = get_new(sha, new_name)  # replaces ov in the cache
                        try:
                            area = compare(ov, nv)
                        except RuntimeError:
                            if loads(nv):
                                ov.drop()
                                raise
                            # Webex published a broken spec: skip it and compare
                            # the next version against the last valid one.
                            nv.drop()
                            cache[old_name] = ov
                            areas.append(empty_area(nv.title, new_name, "invalid"))
                            continue
                        ov.drop()
                        area["file"] = new_name
                        if not is_empty(area):
                            areas.append(area)
                except (RuntimeError, json.JSONDecodeError, subprocess.CalledProcessError) as e:
                    areas.append({"area": new_name or old_name, "file": new_name or old_name,
                                  "status": "error", "error": str(e)[:500], "endpoints_added": [],
                                  "endpoints_removed": [], "endpoints_deprecated": [], "changes": [],
                                  "descriptions": [], "descriptions_total": 0})
            dedupe_across_areas(areas)
            areas = [a for a in areas if not is_empty(a)]
            if areas:
                write_entry(sha, when, msg, areas)
                written += 1
            prev = sha
            save_state(sha)
            print(f"[{n}/{len(commits)}] {sha[:7]} {when} areas={len(areas)} ({time.time() - t0:.1f}s)")
    finally:
        for v in cache.values():
            v.drop()
        shutil.rmtree(tmp, ignore_errors=True)
    return written


def write_entry(sha: str, when: str, msg: str, areas: list[dict]) -> None:
    d = dt.datetime.strptime(when, "%Y-%m-%dT%H:%M:%SZ")
    folder = ENTRIES / d.strftime("%Y")
    folder.mkdir(parents=True, exist_ok=True)
    entry = {"upstream_commit": sha, "upstream_date": when, "upstream_message": msg,
             "upstream_url": f"{CONFIG['upstream_web']}/commit/{sha}", "areas": areas}
    (folder / f"{d:%Y-%m-%d_%H%M%S}_{sha[:7]}.json").write_text(json.dumps(entry, indent=1) + "\n")


# --------------------------------------------------------------------------- rendering

def load_entries() -> list[dict]:
    entries = [json.loads(p.read_text()) for p in sorted(ENTRIES.glob("*/*.json"))]
    return sorted(entries, key=lambda e: e["upstream_date"], reverse=True)


def also(item: dict) -> str:
    return f" _(also in {', '.join(item['also_in'])})_" if item.get("also_in") else ""


def render_area(name: str, parts: list[dict]) -> list[str]:
    out = [f"### {name}", ""]
    for a in parts:
        if a["status"] == "added":
            out.append(f"- 🆕 **New API area added** ({a.get('endpoint_count', '?')} endpoints)")
        elif a["status"] == "removed":
            out.append(f"- 🔴 **API area removed** ({a.get('endpoint_count', '?')} endpoints)")
        elif a["status"] == "invalid":
            out.append("- ⚠️ Webex published an invalid version of this spec (it can't be parsed). "
                       "It was skipped; the next update is compared against the last valid version.")
        elif a["status"] == "error":
            out.append(f"- ⚠️ Could not compare this file: `{a.get('error', '')[:200]}`")
    if out[-1] != "":
        out.append("")

    def section(title: str, items: list[str]) -> None:
        if items:
            out.extend([f"**{title}**", "", *items, ""])

    added = [i for a in parts for i in a["endpoints_added"]]
    removed = [i for a in parts for i in a["endpoints_removed"]]
    deprecated = [i for a in parts for i in a["endpoints_deprecated"]]
    section("New endpoints", [f"- `{i['endpoint']}`" + (f" — {esc(i['summary'])}" if i["summary"] else "")
                              + also(i) for i in added])
    section("Removed endpoints", [f"- 🔴 `{i['endpoint']}`" + (f" — {esc(i['summary'])}" if i["summary"] else "")
                                  + ("" if i.get("deprecated_first") else " _(removed without prior deprecation)_")
                                  + also(i) for i in removed])
    section("Deprecated endpoints", [f"- `{i['endpoint']}`" + (f" — {esc(i['summary'])}" if i["summary"] else "")
                                     + also(i) for i in deprecated])

    for level, title, icon in (("breaking", "Breaking changes", "🔴"),
                               ("warning", "Changes that may affect clients", "🟡"),
                               ("info", "Other changes", "")):
        changes = [c for a in parts for c in a["changes"] if c["level"] == level]
        by_text: OrderedDict = OrderedDict()
        for c in changes:
            by_text.setdefault(c["text"], []).append(c)
        bulk = [t for t, cs in by_text.items() if len(cs) >= BULK_THRESHOLD]
        prefix = f"{icon} " if icon else ""
        lines = []
        for t in bulk:  # the same change on many endpoints: one line, endpoints folded away
            eps = sorted({c["endpoint"] or "(spec-wide)" for c in by_text[t]})
            lines.append(f"- {prefix}{esc(t)} — **{len(eps)} endpoints**")
            lines.append(f"  <details><summary>Show endpoints</summary>{'<br>'.join(f'<code>{esc(e)}</code>' for e in eps)}</details>")
        by_ep: OrderedDict = OrderedDict()
        for c in changes:
            if c["text"] not in bulk:
                by_ep.setdefault(c["endpoint"] or "(spec-wide)", []).append(c)
        for ep, cs in by_ep.items():
            if len(cs) == 1:
                lines.append(f"- {prefix}`{ep}`: {esc(cs[0]['text'])}{also(cs[0])}")
            else:
                lines.append(f"- {prefix}`{ep}`")
                lines.extend(f"  - {esc(c['text'])}{also(c)}" for c in cs)
        section(title, lines)

    total = sum(a["descriptions_total"] for a in parts)
    descs = [d for a in parts for d in a["descriptions"]]
    if total:
        out.append(f"<details><summary>Documentation text changes ({total})</summary>")
        out.append("")
        for d in descs:
            mark = {"changed": "", "added": "➕ ", "removed": "➖ "}[d["kind"]]
            out.append(f"- {mark}{d['where']} — {d['location']}: {esc(d['snippet'])}{also(d)}")
        if total > len(descs):
            out.append(f"- … and {total - len(descs)} more")
        out.extend(["", "</details>", ""])
    return out


def render_day(day: str, entries: list[dict]) -> list[str]:
    out = [f"## {day}", ""]
    by_area: OrderedDict = OrderedDict()
    for e in sorted(entries, key=lambda e: e["upstream_date"]):
        for a in e["areas"]:
            by_area.setdefault(a["area"], []).append(a)
    for name in sorted(by_area):
        out.extend(render_area(name, by_area[name]))
    links = ", ".join(f"[{e['upstream_commit'][:7]}]({e['upstream_url']}) ({e['upstream_date'][11:16]} UTC)"
                      for e in sorted(entries, key=lambda e: e["upstream_date"]))
    out.extend([f"<sub>Upstream updates: {links}</sub>", "", "---", ""])
    return out


def day_summary(entries: list[dict]) -> str:
    counts = {"new": 0, "removed": 0, "breaking": 0, "other": 0, "docs": 0}
    for e in entries:
        for a in e["areas"]:
            counts["new"] += len(a["endpoints_added"])
            counts["removed"] += len(a["endpoints_removed"])
            counts["breaking"] += sum(c["level"] == "breaking" for c in a["changes"])
            counts["other"] += sum(c["level"] != "breaking" for c in a["changes"]) + len(a["endpoints_deprecated"])
            counts["docs"] += a["descriptions_total"]
    return (f"{counts['new']} new endpoints, {counts['removed']} removed, {counts['breaking']} breaking, "
            f"{counts['other']} other changes, {counts['docs']} doc text changes")


HEADER = """\
Generated automatically from [webex/webex-openapi-specs]({web}) by `scripts/build_changelog.py`.
Unofficial and not affiliated with Cisco or Webex. Spec content published by Webex (Cisco), used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); excerpts are shortened and shown as diffs.
Provided as is, without warranty; may be incomplete or wrong. The [official Webex documentation](https://developer.webex.com/docs) is authoritative.
Covers every Webex API area **except Contact Center and AI Receptionist** (incl. its knowledge base endpoints).
Dates are when Webex published the spec update to GitHub (UTC), not necessarily when the API changed in production.

Legend: 🔴 breaking for existing clients · 🟡 may affect clients · 🆕 new API area.
Severity comes from [oasdiff](https://github.com/oasdiff/oasdiff), which is strict: e.g. a new enum value in a response counts as breaking, since a client may not handle it.
"""


def render() -> None:
    entries = load_entries()
    by_day: OrderedDict = OrderedDict()
    for e in entries:
        by_day.setdefault(e["upstream_date"][:10], []).append(e)

    MONTHS.mkdir(exist_ok=True)
    by_month: OrderedDict = OrderedDict()
    for day, es in by_day.items():
        by_month.setdefault(day[:7], []).append((day, es))
    for old in MONTHS.glob("*.md"):
        if old.stem not in by_month:
            old.unlink()
    for month, days in by_month.items():
        lines = [f"# Webex API changelog — {month}", "", HEADER.format(web=CONFIG["upstream_web"]),
                 "[← Back to the overview](../CHANGELOG.md)", ""]
        for day, es in days:
            lines.extend(render_day(day, es))
        (MONTHS / f"{month}.md").write_text("\n".join(lines))

    newest = dt.date.fromisoformat(next(iter(by_day))) if by_day else dt.date.today()
    cutoff = (newest - dt.timedelta(days=30)).isoformat()
    lines = ["# Webex API changelog", "", HEADER.format(web=CONFIG["upstream_web"])]
    lines += ["## Overview by day", "", "| Day | Summary |", "|---|---|"]
    for day, es in list(by_day.items())[:20]:
        lines.append(f"| [{day}](changelog/{day[:7]}.md#{day}) | {day_summary(es)} |")
    lines += ["", "## Monthly archive", ""]
    lines += [f"- [{m}](changelog/{m}.md) — {sum(len(es) for _, es in d)} upstream update(s)"
              for m, d in by_month.items()]
    lines += ["", f"# Last 30 days (since {cutoff})", ""]
    for day, es in by_day.items():
        if day < cutoff:
            break
        lines.extend(render_day(day, es))
    (ROOT / "CHANGELOG.md").write_text("\n".join(lines))
    print(f"Rendered {len(entries)} entries into CHANGELOG.md and {len(by_month)} monthly file(s)")


# --------------------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rebuild", action="store_true", help="delete all entries and start from the baseline")
    ap.add_argument("--render-only", action="store_true", help="only regenerate the Markdown files")
    ap.add_argument("--limit", type=int, help="process at most this many upstream commits")
    args = ap.parse_args()

    if not args.render_only:
        if shutil.which("oasdiff") is None:
            print("oasdiff is not installed (brew install oasdiff)", file=sys.stderr)
            return 1
        if args.rebuild:
            shutil.rmtree(ENTRIES, ignore_errors=True)
            STATE.unlink(missing_ok=True)
        written = process(args.limit)
        print(f"{written} new changelog entr{'y' if written == 1 else 'ies'}")
    render()
    return 0


if __name__ == "__main__":
    sys.exit(main())
