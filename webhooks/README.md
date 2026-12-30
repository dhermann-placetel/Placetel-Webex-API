# Webex webhooks: overview

> **Unofficial.** A structured summary written in our own words, with links to the
> official sources. When in doubt, the [Webex webhook documentation](https://developer.webex.com/docs/webhooks)
> and the API reference are authoritative.
>
> Last checked: **2026-12-30**, against spec commit `2fbab35` of
> [webex/webex-openapi-specs](https://github.com/webex/webex-openapi-specs) and the Webex
> developer guides *Webhooks*, *Register and manage webhooks*, *Receive and verify events*,
> *Webhook event reference* and *Call control*.

Webex documents webhooks across several guides and the API reference, and
some details exist in only one place. This folder brings them together, one
product area at a time.

| Area | Status |
|---|---|
| [Calling](calling/README.md) | ✅ Covered, including a [GET-replacement reference](calling/get-replacement.md) |
| Messaging, Meetings, platform (`applications`, `serviceApp`, `dataSources`, `adminBatchJobs`) | Planned. The resource matrix below already lists them. |
| Contact Center | Out of scope. It uses its own subscription API with different payloads and signatures. |

A machine-readable version of the resource catalogue is in [`webhooks.json`](webhooks.json).

**Source tags** used throughout:

| Tag | Meaning |
|---|---|
| `spec` | Stated in the OpenAPI spec |
| `docs` | Stated in the Webex developer guides |
| `inferred` | Our conclusion from the sources, not stated explicitly. Verify before relying on it. |
| `undocumented` | We found no public documentation |

---

## How Webex webhooks work

1. You **register** a webhook with `POST https://webexapis.com/v1/webhooks`, choosing a
   `resource` (what to observe), an `event` (which change), an optional `filter`, a
   `targetUrl` (your HTTPS endpoint) and a `secret` (used to sign deliveries). `spec` `docs`
2. When a matching event happens, Webex **sends an HTTP POST** to your `targetUrl`. The body
   is a JSON envelope plus a `data` object describing the event. `docs`
3. You **verify the signature**, store the event durably, return a `2xx`, then process it. `docs`

Registrations are managed with `GET /webhooks`, `GET|PUT|DELETE /webhooks/{webhookId}`. `spec`

### Who owns a webhook (`ownedBy`)

| Value | Receives | Who can register |
|---|---|---|
| `creator` (default) | Only events the registering user can see | Any user or bot with read scope on the resource `spec` |
| `org` | Events for the whole organization | Full admins and compliance officers, depending on the resource. Integrations need the admin-level scope. Service Apps can **only** use org-level webhooks. `docs` |

Some filters require `ownedBy: "org"`, for example `hostEmail`/`hostUserId` on meetings and
`ownerEmail`/`ownerId` on converged recordings. `spec` `docs`

A webhook is **disabled automatically** if the user who created it is deleted. `docs`
Existing webhooks keep delivering after the registering token expires. `docs`

### Filters

- Filters narrow deliveries. Combine several with `&`, e.g. `personEmail=a@example.com&roomId=…`. `docs`
- Filters are generally a subset of the query parameters of the resource's list API. Each
  resource supports its own set; see the area pages. `docs`
- You can only filter on IDs you have access to. Otherwise creation fails with an error
  such as `invalid value for filter: roomId`. `docs`

### Wildcards ("firehose")

- `event: "all"` subscribes to a resource's standard events. For most resources these are
  `created`, `updated` and `deleted`. For `meetings` it adds `started` and `ended`; for
  `meetingParticipants` it means `joined` and `left`. Don't assume `all` includes every
  special event. `docs`
- `resource: "all"` + `event: "all"` covers only `memberships`, `messages` and `rooms`, and
  needs read scopes for all three. `docs`

---

## What a delivery looks like

### Envelope (all resources)

| Field | Meaning |
|---|---|
| `id` | ID of the **webhook registration**, not of the event. Don't use it to deduplicate. `docs` |
| `name`, `targetUrl`, `resource`, `event`, `filter` | Copied from the registration |
| `orgId` | Organization that owns the webhook |
| `createdBy` | Person who registered the webhook |
| `appId` | App used to register it |
| `ownedBy` | `creator` or `org` |
| `status` | Always `active` in a delivery |
| `created` | When the webhook was registered |
| `actorId` | Who caused the event (e.g. the message author, or the Calling user whose call it is) |
| `data` | The resource-specific payload |

### "Thin" vs. full payloads

- For most resources `data` is the same JSON object the resource's GET API would return. `docs`
- **Sensitive content is left out.** Message text, for example, is missing and must be
  fetched with `GET /messages/{id}` using your token. `docs`
- The REST API can **lag behind** the webhook. For meetings, Webex states a sync target of
  10 minutes for 99.5% of cases, so an immediate GET may return `404`. `docs`

This decides whether a webhook replaces a GET or only tells you *when* to make one. The
area pages mark this for each resource.

### Signatures

| Header | Algorithm | Notes |
|---|---|---|
| `X-Spark-Signature` | HMAC-SHA1 over the raw body, with your `secret` | Sent for every webhook that has a secret `docs` |
| `X-Webex-Signature` | HMAC-SHA256 **and** HMAC-SHA512 | Only for supported webhook types. Format: `SHA-256=<hex>, SHA-512=<hex>`, lowercase hex. Prefer it when present. `docs` |

- Compute the HMAC over the **unmodified raw bytes**, before parsing JSON.
- Compare in constant time.
- Look up header names case-insensitively; over HTTP/2 they may arrive in lowercase. `docs`

Python example:

```python
import hmac, hashlib

def verify(raw_body: bytes, headers: dict, secret: str) -> bool:
    h = {k.lower(): v for k, v in headers.items()}
    if "x-webex-signature" in h:                      # preferred, when sent
        pairs = dict(p.strip().split("=", 1) for p in h["x-webex-signature"].split(","))
        if "SHA-256" in pairs:
            expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
            return hmac.compare_digest(expected, pairs["SHA-256"])
    if "x-spark-signature" in h:                      # compatibility path
        expected = hmac.new(secret.encode(), raw_body, hashlib.sha1).hexdigest()
        return hmac.compare_digest(expected, h["x-spark-signature"])
    return False
```

---

## Delivery behaviour you must design for

| Topic | What to expect |
|---|---|
| **Failures** | Webex disables a webhook after repeated delivery failures (unreachable endpoint or non-2xx). The threshold isn't fixed or published. A disabled webhook **is not re-enabled automatically**. `docs` |
| **Re-enabling** | `PUT /webhooks/{webhookId}` with `status: "active"`. Fix the cause first: old failures can still count, so it may be disabled again quickly. `docs` |
| **Duplicates** | Possible. Make handlers idempotent. `docs` |
| **Ordering** | Not guaranteed. For Calling, Webex explicitly says events can arrive out of order (see [telephony_calls](calling/telephony_calls.md#out-of-order-events)). `docs` |
| **Acknowledge** | Return `2xx` only after the event is durably stored or processed. `docs` |
| **Limits** | Registration limits depend on ownership, resource and filter, and wildcards can count several times. Webex doesn't publish fixed numbers. Ask developer support before provisioning at scale. `docs` |

**Practical consequence:** webhooks reduce polling, but they don't make it unnecessary.
Watch your registrations' `status` (a cheap `GET /webhooks` every few minutes) and do a
full **re-sync after any gap**, such as downtime or a disabled webhook. `inferred`

---

## Resource matrix (all areas)

Events and filters come from the Webex event reference `docs`. The resource list comes from the spec `spec`.

| Resource | Events | Area | Notes |
|---|---|---|---|
| `messages` | created, deleted | Messaging | Text not included: GET needed. Bots get group messages only when mentioned. |
| `memberships` | created, updated, deleted | Messaging | `deleted` only for group rooms |
| `rooms` | created, updated, migrated | Messaging | `migrated`: the room ID changed (data residency) |
| `attachmentActions` | created | Messaging | Card submissions |
| `meetings` | created, updated, deleted, started, ended | Meetings | |
| `meetingParticipants` | joined, left | Meetings | |
| `recordings` | created, updated, deleted | Meetings | No event when a recording is moved to the trash |
| `meetingTranscripts` | created | Meetings | |
| `telephony_calls` | created, updated, deleted | **Calling** | [Details](calling/telephony_calls.md) |
| `telephony_conference` | created, updated, deleted | **Calling** | [Details](calling/telephony_conference.md) |
| `telephony_mwi` | updated | **Calling** | [Details](calling/telephony_mwi.md) |
| `telephony_agent` | updated | **Calling** | [Call queues](calling/call-queues.md). Needs an interest registration. |
| `telephony_agentMonitoring` | updated | **Calling** | [Call queues](calling/call-queues.md). Needs an interest registration. |
| `telephony_queue` | updated | **Calling** | [Call queues](calling/call-queues.md). Needs an interest registration. |
| `telephony_queueMonitoring` | updated | **Calling** | [Call queues](calling/call-queues.md). Needs an interest registration. |
| `telephony_hookstatus`, `telephony_services` | ? | **Calling** | Only mentioned in [interest registrations](calling/interest-registrations.md). `undocumented` |
| `convergedRecordings` | created, updated, deleted | **Calling** | [Details](calling/convergedRecordings.md) (call recordings) |
| `uc_counters` | updated | **Calling** (Dedicated Instance) | [Details](calling/uc_counters.md) |
| `dataSources` | created, updated, deleted | Platform | |
| `serviceApp` | authorized, deauthorized | Platform | `data.authorizerOrgId` = the customer org |
| `applications` | created, updated, deleted | Platform | Org-level only. May need enabling for your org. Not in the spec's resource list. |
| `adminBatchJobs` | statusChanged | Platform | Filter by `jobType`, or you may get more than you scheduled |

**Spec inconsistency:** the description of `ownedBy` also mentions `videoMeshAlerts`,
`controlHubAlerts` and `messaging`. None of these appear in the spec's `resource` list or in
the event reference. `spec`
