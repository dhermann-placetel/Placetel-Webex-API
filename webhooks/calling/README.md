# Webex Calling webhooks

**Start here → [What you can learn from Calling webhooks](payload-insights.md)**: an information map plus per-webhook payload details, derived metrics and limits. It also covers the fact that there are **no webhooks for settings changes**.

> Unofficial summary, last checked 2026-12-30. See the [overview](../README.md) for
> registration, signatures, delivery behaviour and source tags.
> Official sources: [Webhook event reference](https://developer.webex.com/docs/webhook-event-reference),
> [Call control guide](https://developer.webex.com/docs/call-control).

## Resources at a glance

| Resource | Events | `data.eventType` values | Interest registration | Org-level | Page |
|---|---|---|---|---|---|
| `telephony_calls` | created, updated, deleted | 18 call events (`received`, `answered`, `held`, …) | Not needed | Yes | [telephony_calls](telephony_calls.md) |
| `telephony_conference` | created, updated, deleted | `undocumented` | Not needed | `undocumented` | [telephony_conference](telephony_conference.md) |
| `telephony_mwi` | updated | `undocumented` | Not needed | `undocumented` | [telephony_mwi](telephony_mwi.md) |
| `telephony_agent` | updated | `join`, `state`, `code` | **Required** (`Agent`) | Yes | [call-queues](call-queues.md#telephony_agent) |
| `telephony_agentMonitoring` | updated | `updated` | **Required** (`Agent Monitoring`) | Yes | [call-queues](call-queues.md#telephony_agentmonitoring) |
| `telephony_queue` | updated | 24 queue events (`callAdded`, `callAbandoned`, …) | **Required** (`Queue`) | Yes | [call-queues](call-queues.md#telephony_queue) |
| `telephony_queueMonitoring` | updated | `updated` | **Required** (`Queue Monitoring`) | Yes | [call-queues](call-queues.md#telephony_queuemonitoring) |
| `telephony_hookstatus` | ? | ? | **Required** (`Hook Status`) | ? | [interest-registrations](interest-registrations.md#undocumented-resources) |
| `telephony_services` | ? | ? | **Required** (`Services`) | ? | [interest-registrations](interest-registrations.md#undocumented-resources) |
| `convergedRecordings` | created, updated, deleted | – | Not needed | Yes | [convergedRecordings](convergedRecordings.md) |
| `uc_counters` | updated | – | Not needed | Org-wide only | [uc_counters](uc_counters.md) |

When they appeared in the public spec (from [our changelog](../../CHANGELOG.md)):
`telephony_calls`, `telephony_conference` and `telephony_mwi` on 2025-12-05; the interest
registration API on 2026-08-19.

## Things that apply to all Calling webhooks

### Two-level structure: `event` and `data.eventType`
- The webhook `event` is coarse (`created` / `updated` / `deleted`).
- The actual Calling event is in **`data.eventType`**, e.g. `answered`, `held`, `callAbandoned`.
- You register for the coarse event and branch on `eventType` in your handler. `docs`

Every Calling `data` object also carries: `docs`

| Field | Meaning |
|---|---|
| `eventTimestamp` | When Webex emitted the event (ISO 8601). Use it for ordering. |
| `actorType` | `PEOPLE`, `PLACE` (workspace), `VIRTUAL_LINE` or `CALL_QUEUE` |
| `eventType` | The specific event, as above |

The envelope's `actorId` identifies the person, workspace, virtual line or call queue the event is about. `docs`

### Users only, for now
- `telephony_calls`, `telephony_conference` and `telephony_mwi` are delivered only for
  **Webex Calling users**. `docs`
- Interests for workspaces and virtual lines are accepted but have no effect yet, so expect
  no call events for those. `docs` `inferred`
- **Exception:** `telephony_agentMonitoring` is also emitted for workspaces and virtual lines. `docs`

### Who can register what

| Use case | `ownedBy` | Scope on the registering token |
|---|---|---|
| A user's own calls / voicemail | `creator` | `spark:calls_read` `inferred` (from the general rule that registration needs read scope on the resource) |
| All users of an org: admin integration or **Service App** | `org` | `spark-admin:calls_read` `docs` |
| Interest registrations | – | `spark-admin:calls_read`, even for POST and DELETE `spec` `docs` |
| Converged recordings | see [page](convergedRecordings.md) | recordings scopes |
| `uc_counters` | org-wide | `wxc-dedicateduc:admin_perfmon_read` `docs` |

- Service Apps can only use org-level webhooks. `docs`
- Webex notes that only a subset of telephony resources supports org-level registration.
  It explicitly lists calls, agent, agentMonitoring, queue and queueMonitoring with
  `spark-admin:calls_read`. `docs`

### Interest registrations
Some resources emit **nothing** until an admin has registered an *interest* for them, in
addition to the webhook itself. Interests apply organization-wide and expire (default 60
days). See [interest-registrations.md](interest-registrations.md).

## Reducing GET requests
See **[get-replacement.md](get-replacement.md)**: which Calling GET endpoints a webhook can
replace, which only need calling after an event, and how to cache the rest.
