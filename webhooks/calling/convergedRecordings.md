# `convergedRecordings`

Notifies you about **call recordings** (Webex calls "converged recordings" the recordings
API shared between products; for now it covers call recordings).

> Sources: [Webhook event reference](https://developer.webex.com/docs/webhook-event-reference),
> [Register and manage webhooks](https://developer.webex.com/docs/register-and-manage-webhooks),
> spec (`Converged Recordings` endpoints). Last checked 2026-12-30.

| | |
|---|---|
| Events | `created` (new recording), `updated`, `deleted` `docs` |
| Org-level | Supported (`ownedBy: "org"`) `spec` |
| Interest registration | Not needed |

## Scopes
The event reference doesn't name the webhook scopes. The general rule is "read scope on the
resource", and the recordings API uses: `spec`

| Role | Scope |
|---|---|
| User (own recordings) | `spark:recordings_read` |
| Admin | `spark-admin:recordings_read` |
| Compliance officer | `spark-compliance:recordings_read` |

We assume the same scopes apply to the webhook. `inferred`

## Filters `docs`

| Filter | Meaning |
|---|---|
| `recordingId` | One recording |
| `ownerId`, `ownerEmail` | Recording owner. **Requires `ownedBy: "org"`.** |
| `ownerType` | Owner type |
| `serviceType` | Service the recording belongs to |
| `storageRegion` | Region where it is stored |
| `locationId` | Location |

## Payload
**`undocumented`**: no published `data` schema for this resource. Expect at least the
recording ID. Download links in the recordings API are temporary, so plan to call
`GET /convergedRecordings/{recordingId}` (details, download links) and, if needed,
`/metadata` **after** the `created` event. `inferred`

## Replacing GETs

| Instead of | Do |
|---|---|
| Polling `GET /convergedRecordings` or `GET /admin/convergedRecordings` for new items | React to `created`, then GET the single recording |
| Re-checking whether recordings still exist | React to `deleted` |

See [get-replacement.md](get-replacement.md).
