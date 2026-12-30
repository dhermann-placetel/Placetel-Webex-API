# `telephony_conference`

Notifies you about Webex Calling **conference calls**: ad-hoc conferences a user builds from
calls with the Conference Controls API or a phone. Not Webex Meetings.

> Sources: [Webhook event reference](https://developer.webex.com/docs/webhook-event-reference),
> [Conference Controls API](https://developer.webex.com/docs/api/v1/conference-controls). Last checked 2026-12-30.

| | |
|---|---|
| Events | `created`: a conference is created. `updated`: a conference changes (held, resumed, muted, unmuted, participant muted/unmuted, participant deafened/undeafened, updated). `deleted`: the conference ended. `docs` |
| Filters | None listed `docs` |
| Scope | `spark:calls_read` for user level `inferred` |
| Org-level | `undocumented`. The Call control guide doesn't list this resource among those supporting org-level registration. |
| Interest registration | Not needed `docs` |
| Delivered for | Webex Calling users only `docs` |

## Payload
**`undocumented`.** The public guides list the events but publish no `data` schema for this
resource. Webex's general rule is that `data` mirrors the resource's GET representation, so
expect something close to `GET /telephony/conference`. Verify with a test event before
relying on specific fields. `inferred`

## Replacing GETs
Use the event as a **trigger**: call `GET /telephony/conference` (or
`/conference/members/{memberId}/conference`) only after a `created`/`updated` event, instead
of polling. Once you've confirmed the payload contains what you need, you can skip the GET.
See [get-replacement.md](get-replacement.md).
