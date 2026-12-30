# `telephony_calls`

Notifies you as calls move through their states: ringing, answered, held, transferred,
ended and more. The most useful Calling webhook for replacing call-state polling.

> Sources: [Webhook event reference](https://developer.webex.com/docs/webhook-event-reference),
> [Call control guide – Webhook payload schemas](https://developer.webex.com/docs/call-control),
> [Call Controls API](https://developer.webex.com/docs/api/v1/call-controls). Last checked 2026-12-30.

## Registration

| | |
|---|---|
| Events | `created` (call started or received), `updated` (any change), `deleted` (call ended) `docs` |
| Wildcard | `event: "all"` covers all three `docs` |
| Scope | User level: `spark:calls_read` `inferred`. Org level (`ownedBy: "org"`): `spark-admin:calls_read` `docs` |
| Interest registration | Not needed `docs` |
| Delivered for | Webex Calling users only `docs` |

### Filters `docs`

| Filter | Values / notes |
|---|---|
| `personality` | `originator`, `terminator`, `clickToDial` |
| `state` | `connecting`, `alerting`, `connected`, `held`, `remoteHeld`, `disconnected` |
| `number` | Calls to a given address or number |
| `callType` | `location`, `organization`, `external`, `emergency`, `repair`, `other` |
| `personId` | Matches a `personId` **in the event data**, which can be the *remote* party. Not the call owner. |
| `actorId` + `actorType=PEOPLE` | Selects the **call owner** (the user whose call leg it is). Use with `ownedBy: "org"`. |

- **Gotcha:** to follow one specific user's calls, use
  `actorId=<personId>&actorType=PEOPLE` (org-level), **not** `personId=…`. `docs`
- The event reference lists `actorId`/`actorType` only for `created` and `updated`, not for
  `deleted`. With an actor filter you may therefore not receive the end of the call; check
  `state: disconnected` on `updated` events as well. `docs` `inferred`

Example: org-wide, one user, all call events:

```json
{
  "name": "Calls of one user",
  "targetUrl": "https://example.com/hooks/calls",
  "resource": "telephony_calls",
  "event": "all",
  "ownedBy": "org",
  "filter": "actorId=<personId>&actorType=PEOPLE",
  "secret": "<unique secret>"
}
```

## Payload

`data.eventType` values `docs`:

| Group | eventType |
|---|---|
| Call setup | `originating`, `originated`, `received` |
| Call progress | `answered`, `held`, `resumed`, `transferred`, `forwarded`, `retrieved`, `pickedUp`, `bargedIn`, `updated` |
| Recording | `recordingStarting`, `recordingStarted`, `recordingPaused`, `recordingResumed`, `recordingStopped` |
| End | `disconnected` |

`data` fields (always present = ●) `docs`:

| Field | ● | Meaning |
|---|---|---|
| `callId` | ● | ID of this call leg. Key your state by it. |
| `callSessionId` | ● | Shared by all legs of one call session, so use it to correlate legs (e.g. after a transfer) |
| `personality` | ● | `originator`, `terminator` or `clickToDial` |
| `state` | ● | `connecting`, `alerting`, `connected`, `held`, `remoteHeld`, `disconnected` |
| `remoteParty` | ● | Other party: `name`, `number`, `personId` / `placeId` / `virtualLineId`, `id`, `idType`, `privacyEnabled`, `callType`. Name, number and IDs are left out when privacy is on. |
| `created` | ● | Call creation time |
| `muteCapable`, `muted` | ● | Mute support and state |
| `answered`, `disconnected` | | Timestamps |
| `appearance` | | Line appearance number (order on devices) |
| `redirections` | | Earlier redirections: `reason` (`busy`, `noAnswer`, `unavailable`, `unconditional`, `timeOfDay`, `divert`, `followMe`, `huntGroup`, `callQueue`, `unknown`) + `redirectingParty` |
| `recall` | | Recall details, e.g. park recall |
| `recordingState` | | `pending`, `started`, `paused`, `stopped`, `failed` |
| `allowedRecordingControls` | | Subset of `record`, `pause`, `stop`, `resume` |
| `completedElsewhere` | | Answered on another device or by another member |
| `parkedAgainstParty` | | Party the call is parked against |
| `executiveId` | | Executive, for executive/assistant setups |
| `endpointId`, `endpointType` | | Device or app handling the call: `CALLING_DEVICE`, `APPLICATION`, `HOTDESKING_GUEST` |
| `networkEndpointNumber`, `networkEndpointType` | | `EXECUTIVE_ASSISTANT` or `SINGLE_NUMBER_REACH` |

Plus the common `eventTimestamp`, `actorType` and `eventType` (see [Calling overview](README.md)).

**Is a follow-up GET needed?** Usually not. `data` is the same call object that
`GET /telephony/calls/{callId}` returns, so the webhook alone is enough to track call
state. `docs` What the payload doesn't give you is call **history** or **CDR-level
detail**; see [get-replacement.md](get-replacement.md).

Shortened example (IDs replaced with placeholders):

```json
{
  "resource": "telephony_calls",
  "event": "created",
  "ownedBy": "org",
  "actorId": "<personId of the call owner>",
  "data": {
    "actorType": "PEOPLE",
    "eventType": "received",
    "eventTimestamp": "2026-01-07T22:11:00.023Z",
    "callId": "<callId>",
    "callSessionId": "<callSessionId>",
    "personality": "terminator",
    "state": "alerting",
    "remoteParty": { "number": "+4930123456", "privacyEnabled": false, "callType": "external" },
    "created": "2026-01-07T22:11:00.018Z",
    "muteCapable": false,
    "muted": false
  }
}
```

## Out-of-order events

Webex states that `telephony_calls` events **can arrive out of order**. `docs` A robust handler:

1. Keeps state per `data.callId`.
2. Applies an event only if its `data.eventTimestamp` is newer than the last one applied.
3. Treats a `deleted` that arrives before its `created` as final: when the late
   `created` comes in, the call stays ended.
4. Handles equal timestamps by checking whether the event type still makes sense in the current state.
5. Is idempotent, because duplicates can also happen.

## Related APIs
- `GET /telephony/calls`, `GET /telephony/calls/{callId}`: user level
- `GET /telephony/calls/members/{memberId}/calls[/{callId}]`: admin / Service App
- `GET /telephony/calls/history`, `/members/{memberId}/history`: recent call history
- `GET /cdr_feed`, `GET /cdr_stream`: CDRs for reporting (`spark-admin:calling_cdr_read`)
