# `telephony_mwi`

**Message Waiting Indicator.** Notifies you when a Webex Calling user's voicemail box
changes: a message arrives, is deleted, or is marked read or unread.

> Sources: [Webhook event reference](https://developer.webex.com/docs/webhook-event-reference). Last checked 2026-12-30.

| | |
|---|---|
| Events | `updated` only `docs` |
| Filters | None listed `docs` |
| Scope | `spark:calls_read` for user level `inferred` |
| Org-level | `undocumented` |
| Interest registration | Not needed `docs` |
| Delivered for | Webex Calling users only `docs` |

## Payload
**`undocumented`.** There is no public `data` schema. Expect at least the affected user
(envelope `actorId`) and possibly message counts. Verify with a test event. `inferred`

## Replacing GETs
This is the webhook that removes **voicemail polling**:

| Instead of polling | Do |
|---|---|
| `GET /telephony/voiceMessages/summary` (new/old counts) | Call it only after an `updated` event for that user |
| `GET /telephony/voiceMessages` (message list) | Same: refresh the list only after an event |
| Admin variants `/telephony/voiceMessages/members/{memberId}/…` | Same, per `actorId` |

See [get-replacement.md](get-replacement.md).
