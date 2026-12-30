# Which Calling GET requests can webhooks replace?

A reference for cutting down polling against the Webex Calling APIs. It answers, for each
group of GET endpoints, whether a webhook makes the request unnecessary, only tells you
*when* to make it, or doesn't help at all, and what to do instead.

> Unofficial, last checked 2026-12-30 against spec commit `2fbab35`. Tags as in the
> [overview](../README.md#how-webex-webhooks-work): `docs`, `spec`, `inferred`, `undocumented`.
> "Recommendation" rows are our engineering advice, not Webex guidance.

## Summary

- The Cloud Calling spec has **about 560 GET endpoints** (AI Receptionist excluded). Webhooks
  cover **live activity**: calls, conferences, voicemail, queues, recordings, batch jobs.
  That's roughly 40 of them.
- **Configuration** has no webhooks at all: people, locations, numbers, devices, settings,
  features. The savings there come from **caching**, and from reading the
  [admin audit log](#detecting-configuration-changes-without-webhooks) instead of re-reading everything.

## Legend

| Symbol | Meaning |
|---|---|
| ✅ **Replace** | The webhook payload carries the same data. Stop polling and keep one initial load plus a re-sync after gaps. |
| 🔔 **Trigger** | The webhook says *that* something changed but not everything you need. Call the GET only after an event, never on a timer. |
| 🟰 **Webhook-only** | The data is only available via webhook; there's no GET to replace. |
| ❌ **No webhook** | Keep the GET, but cache it (see [cache classes](#b-endpoints-without-webhooks-cache-classes)). |

---

## A. Endpoints a webhook covers

| GET endpoint(s) | Webhook | Status | How |
|---|---|---|---|
| `/telephony/calls`, `/telephony/calls/{callId}`, `/telephony/calls/members/{memberId}/calls[/{callId}]`, `/members/me/…` | [`telephony_calls`](telephony_calls.md) | ✅ | The payload is the call object `docs`. Keep state per `callId` and respect [ordering](telephony_calls.md#out-of-order-events). Use one GET to seed state at startup and after outages. |
| `/telephony/calls/history`, `/members/{memberId}/history` | `telephony_calls` | 🔔 / partial | You can build your own history from events. For an authoritative, complete history, read it **after** `deleted` events or once a day, not continuously. `inferred` |
| `/cdr_feed`, `/cdr_stream` | – | ❌ | CDRs are reporting data with far more fields; webhooks don't replace them. `/cdr_stream` is already designed for continuous retrieval. `docs` |
| `/telephony/conference`, `/conference/members/{memberId}/conference` | [`telephony_conference`](telephony_conference.md) | 🔔 | Payload `undocumented`, so GET after `created`/`updated`. Upgrade to ✅ once you've verified the payload. |
| `/telephony/voiceMessages/summary`, `/telephony/voiceMessages` (+ `members/{memberId}` and `members/me` variants) | [`telephony_mwi`](telephony_mwi.md) | 🔔 | GET summary or list only after an `updated` event for that user (`actorId`). |
| `/convergedRecordings`, `/admin/convergedRecordings` (lists) | [`convergedRecordings`](convergedRecordings.md) | 🔔 | Stop polling lists. On `created`, GET the single recording. |
| `/convergedRecordings/{id}`, `/{id}/metadata` | `convergedRecordings` | 🔔 | Still needed for details and temporary download links, but only once per recording. `inferred` |
| Agent ACD state: `agentACDState` in `/telephony/config/people/me/settings/queues` | [`telephony_agent`](call-queues.md#telephony_agent) `state` | ✅ | The state event has the state, who changed it and timestamps `docs` |
| Agent ↔ queue membership: `/telephony/config/queues/agents`, `/queues/agents/{id}` | `telephony_agent` `join` | 🔔 / partial | `join` events report joined/unjoined/unassigned per queue. Admin changes to assignments may still need a periodic sync. `inferred` |
| Live queue metrics (calls waiting, wait times, staffed agents) | [`telephony_queueMonitoring`](call-queues.md#telephony_queuemonitoring) | 🟰 | No public GET exists for these. `inferred` |
| Per-call queue events (added, answered, abandoned, overflowed…) | [`telephony_queue`](call-queues.md#telephony_queue) | 🟰 | Real time only via webhook. For reporting, combine with CDRs. |
| Agent call-time averages | [`telephony_agentMonitoring`](call-queues.md#telephony_agentmonitoring) | 🟰 | |
| Batch job status: `/telephony/config/jobs/{type}/…/{jobId}` (types in the spec: `callRecording`, `devices`, `locations`, `numbers`, `person`, `schedules`, `updateRoutingPrefix`) | `adminBatchJobs` `statusChanged` | 🔔 | Stop polling job status. Wait for the event, then GET the job once for results or errors. Use a `jobType` filter. Which job types emit events isn't fully documented. `docs` `inferred` |
| `/hotdesk/sessions`, `/hotdesk/sessions/{sessionId}` | – | ❌ | No hot desk webhook. After `POST /hotdesk/sessions`, poll that one session until it leaves `pending`, with backoff. |

**Remember the prerequisites:** queue resources need an
[interest registration](interest-registrations.md), and org-wide reception needs
`ownedBy: "org"` with `spark-admin:calls_read`.

---

## B. Endpoints without webhooks: cache classes

None of the following has a webhook. They're grouped by how often the data really changes.
TTLs are **recommendations**; tune them to your workload.

| Class | Examples (path prefixes) | Changes when | Recommended strategy |
|---|---|---|---|
| **1 · Reference data** | Supported device models (`/telephony/config/supportedDevices`), announcement languages, text-to-speech voices (`/telephony/config/textToSpeech/voices`), data policy regions | Webex releases | Cache **24 h or more**. Refresh on app start or deploy. |
| **2 · Org structure** | `/locations`, `/telephony/config/locations`, `/people`, `/workspaces`, `/telephony/config/virtualLines`, numbers inventory, PSTN connection per location (`/telephony/pstn/locations/…`), `/devices`, `/telephony/config/devices` | Admin actions (onboarding, moves) | Cache **hours**. Nightly full sync plus [audit log](#detecting-configuration-changes-without-webhooks) delta. Update the cache from your own writes. |
| **3 · Features** | Locations' `queues`, `huntGroups`, `autoAttendants`, `callParks`, `callPickups`, `voicemailGroups`, `paging`, `schedules`, `operatingModes`, `announcements` | Admin actions | Like class 2, typically **1–6 h**. |
| **4 · Per-user call settings** | `/telephony/config/people/{id}/settings/*` (about 70 GETs: forwarding, DND, voicemail, call waiting, …), `/executive`, `/outgoingPermission`, `/applications` | Admins **and the users themselves** (Webex app, phone, feature codes) | **Read on demand** with a short TTL (**minutes**). Don't preload all users × all settings. If you show state, refresh on view. |
| **5 · Inventory you write yourself** | Anything your integration creates (devices, numbers, users) | Your own requests | Don't re-GET after a successful write. Update the cache from your request and response. |

Users can change class 4 settings without any admin involvement, so this is the class where
stale caches cause visible bugs. The undocumented `telephony_services` resource might
eventually cover it ([see](interest-registrations.md#undocumented-resources)). Until Webex
documents it, treat class 4 as "no webhook". `inferred`

---

## Detecting configuration changes without webhooks

Changes made by admins in Control Hub, or by other integrations, appear in the **admin audit
log**:

- `GET /adminAudit/events` (Admin API; filter by time range and category, paged, up to one year back) `spec`
- `GET /adminAudit/eventCategories` lists the categories `spec`

**Pattern** (recommendation):
1. Poll the audit log every few minutes with `from = last check`.
2. Map changed objects to cache keys and invalidate only those.
3. Fall back to a full sync nightly, or if the audit poll fails.

One cheap request replaces hundreds of config GETs. We haven't verified how completely
every Calling setting change appears in the audit log, so test the categories that matter
to you. Changes users make to their own settings (class 4) are probably **not** admin audit
events. `inferred`

---

## General rules for fewer requests

1. **Seed once, then listen:** one full load at startup, then webhooks.
2. **Re-sync after gaps:** watch webhook `status` via `GET /webhooks`. After downtime or a
   disabled webhook, reload the affected state.
3. **Prefer list endpoints** with large page sizes over per-item GETs when you need many objects.
4. **Use org-level webhooks** (`ownedBy: "org"`) rather than one webhook per user. Watch
   the registration limits ([overview](../README.md#delivery-behaviour-you-must-design-for)).
5. **Respect `429` and `Retry-After`.** Pausing politely is cheaper than retry storms.
6. **Expect REST lag:** if a GET right after an event returns stale data or `404`, retry
   with backoff rather than treating it as missing. `docs` (stated for meetings)
