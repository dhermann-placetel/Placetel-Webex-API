# What you can learn from Webex Calling webhooks

This page is organised by **information you want** rather than by API. For each Calling
webhook it shows what the payload tells you directly, what you can **derive** from it, and
what it doesn't tell you. Click a section to expand it.

> Unofficial, last checked 2026-12-30. Tags: `docs` stated by Webex, `inferred` our
> derivation (verify in your org), `undocumented` no public schema. Field lists come from
> the [Call control guide](https://developer.webex.com/docs/call-control); registration
> details are on the resource pages linked below.

---

## First: there are no webhooks for settings changes

The webhook resource lists in the specs (all areas except Contact Center) contain **no
resource for configuration**. `spec` You get **no notification** when any of these change:

| Not notified | Examples |
|---|---|
| People / workspaces / virtual lines | Created, deleted, renamed, licence or number changes |
| Call settings | Forwarding, DND, call waiting, voicemail settings, simultaneous or sequential ring, selective rules, executive/assistant, outgoing permissions, caller ID, … |
| Locations, numbers, devices | Number assignment, device added or removed, device settings |
| Features | Hunt groups, auto attendants, call parks, schedules; call queue *configuration* |

**The only exceptions, and only partly:**

| Webhook | What config-like information it carries |
|---|---|
| [`telephony_agent`](#telephony_agent-call-queue-agents) | Which queues an agent is joined to, unjoined from or unassigned from, plus skill level, sign-off permission and auto-answer per queue (`join` events). Agent ACD state. |
| [`telephony_calls`](#telephony_calls-every-call-leg) | **Indirect hints only**: a call forwarded with reason `unconditional` shows that *Call Forward Always* was active at that moment, and so on. See [derived insights](#derived-config-hints-from-call-events). |
| `telephony_services` | **Undocumented.** It needs the `Services` interest, and the name suggests call-service changes, but nothing is published. [More](interest-registrations.md#undocumented-resources) |
| `adminBatchJobs` | Status of bulk jobs (moves, number changes, …), not the resulting configuration |

For everything else, see [get-replacement.md, cache classes](get-replacement.md#b-endpoints-without-webhooks-cache-classes)
and the [admin audit log pattern](get-replacement.md#detecting-configuration-changes-without-webhooks).

**Virtual lines and workspaces:** call, conference and voicemail webhooks are currently
delivered **only for Webex Calling users** (people). Workspaces and virtual lines appear as
the **remote party** of a user's call, and as agents in queue events, but you don't get
their own call legs. `docs`

---

## Information map

Which webhook to use for which question. ● = direct from the payload, ◐ = derivable, – = not available.

| You want to know… | `telephony_calls` | `telephony_queue` | `telephony_agent` | `telephony_queueMonitoring` | `telephony_agentMonitoring` | `telephony_mwi` | `telephony_conference` | `convergedRecordings` |
|---|---|---|---|---|---|---|---|---|
| Is a user on a call / ringing / on hold? (presence) | ● | – | – | – | – | – | ◐ | – |
| Caller / callee number and name | ● | ● | ◐ (wrap-up) | – | – | – | ? | – |
| Internal vs. external call | ● | ● | ◐ | – | – | – | – | – |
| Ring time, talk time, missed calls | ◐ | ◐ | – | – | – | – | – | – |
| How a call was routed (forward, hunt group, queue, pickup, park) | ● | ● | – | – | – | – | – | – |
| Which device or app handled the call | ● | – | – | – | – | – | – | – |
| Recording state of a live call | ● | – | – | – | – | – | – | – |
| A recording is ready / deleted | – | – | – | – | – | – | – | ● |
| Calls waiting in a queue, wait times | – | ◐ | – | ● | – | – | – | – |
| Why a queue call left (answered, abandoned, overflow, night/holiday) | – | ● | – | – | – | – | – | – |
| Agent available / unavailable / wrap-up, and why | – | – | ● | ◐ (counts) | – | – | – | – |
| Wrap-up codes per call | – | – | ● | – | – | – | – | – |
| Agent average handling times | – | – | ◐ | – | ● | – | – | – |
| Voicemail changed | – | – | – | – | – | ● (trigger) | – | – |
| Conference started / changed / ended | – | – | – | – | – | – | ● | – |

---

## `telephony_calls`: every call leg

One event per state change of a **call leg** (one user's side of a call). Events: `created`,
`updated`, `deleted`. The detail is in `data.eventType`. Registration: [telephony_calls.md](telephony_calls.md).

<details>
<summary><b>What you get directly: field by field</b></summary>

| Field | What it tells you | Use it for |
|---|---|---|
| envelope `actorId` | The **user** whose call leg this is | Key for presence and per-user stats |
| `callId` | This call leg | State machine key |
| `callSessionId` | The whole call session across legs | Link both sides of an internal call, follow transfers, join with queue events and wrap-up codes |
| `personality` | `originator` (outgoing), `terminator` (incoming), `clickToDial` | Call direction |
| `state` | `connecting`, `alerting`, `connected`, `held`, `remoteHeld`, `disconnected` | Live presence: "ringing", "on a call", "on hold", "held by the other side" |
| `remoteParty.number` / `.name` | The other party's number and display name | Screen pop, CRM lookup, caller ID display |
| `remoteParty.personId` / `placeId` / `virtualLineId` / `idType` | The other party, if it's a user (`PEOPLE`), workspace (`PLACE`) or virtual line in your org | Internal call graphs, "who called whom" |
| `remoteParty.callType` | `location`, `organization`, `external`, `emergency`, `repair`, `other` | Internal vs. external, emergency-call alerting |
| `remoteParty.privacyEnabled` | The caller withheld their identity (name, number and IDs are then absent) | Count anonymous calls |
| `created` / `answered` / `disconnected` | Timestamps | Durations (see derived) |
| `redirections[]` | Every redirection before the call reached this leg: `reason` + `redirectingParty` | Routing analysis (see below) |
| `recall` | The call is a recall, e.g. a parked call returning | Park timeout monitoring |
| `parkedAgainstParty` | The call is parked against this party | Park dashboards |
| `completedElsewhere` | Answered somewhere else: another device, shared line or group member | Don't count as missed |
| `appearance` | Line appearance number on the device | Multi-line phones |
| `endpointId` / `endpointType` | Device (`CALLING_DEVICE`), app (`APPLICATION`) or hot desk guest (`HOTDESKING_GUEST`) | Desk phone vs. app usage, hot desk usage |
| `networkEndpointNumber` / `networkEndpointType` | Call delivered to an external number via `SINGLE_NUMBER_REACH`, or an `EXECUTIVE_ASSISTANT` leg | SNR usage, executive/assistant flows |
| `executiveId` | The executive on whose behalf an assistant handles the call | Executive/assistant reporting |
| `recordingState` | `pending`, `started`, `paused`, `stopped`, `failed` | Compliance: alert on `failed` |
| `allowedRecordingControls` | What can be done now: `record`, `pause`, `stop`, `resume` | Show the right buttons in your UI |
| `muteCapable` / `muted` | Mute support and state | Softphone UIs |
| `eventTimestamp` | When the event was emitted | Ordering (events can arrive out of order) |

</details>

<details>
<summary><b>What each <code>eventType</code> tells you</b></summary>

What changes with each event is partly our reading of the event names and field
descriptions. `inferred`

| eventType | Meaning | Fields worth reading at this point |
|---|---|---|
| `originating` | User starts dialling an outgoing call | `remoteParty.number` (dialled number), `endpointType` |
| `originated` | Outgoing call set up, far end being reached | `state` (`connecting`/`alerting`) |
| `received` | Incoming call ringing | `remoteParty.*` (caller ID), `redirections[]` (how it got here), `recall` |
| `answered` | Call connected | `answered` timestamp, `endpointId`/`endpointType` (which device), `completedElsewhere` |
| `held` / `resumed` | Hold on / off | `state` |
| `transferred` | Call transferred | `remoteParty` (new party), `callSessionId` |
| `forwarded` | Call forwarded onward | `redirections[]` |
| `pickedUp` | Call picked up (call pickup / directed pickup) | `remoteParty`, `redirections[]` |
| `retrieved` | Call retrieved, e.g. from park | `parkedAgainstParty`, `recall` |
| `bargedIn` | Someone barged into the call | – |
| `recordingStarting` … `recordingStopped` | Recording lifecycle | `recordingState`, `allowedRecordingControls` |
| `updated` | Other change | Compare with previous state |
| `disconnected` | Call ended | `disconnected` timestamp |

</details>

<details>
<summary><b>Derived metrics (computed from the events)</b></summary>

All `inferred`: they follow from the fields, but aren't Webex-defined metrics.

| Metric | How |
|---|---|
| Presence ("busy on a call") | Any leg of the user with `state` ∈ {`alerting`, `connected`, `held`, `remoteHeld`} |
| Ring time | `answered − created` (incoming legs) |
| Talk time | `disconnected − answered` |
| Missed call | `personality = terminator`, ends without `answered`, and `completedElsewhere` ≠ true |
| Outgoing unanswered | `personality = originator`, ends without `answered` |
| Hold time | Sum of intervals between `held` and `resumed` |
| Internal vs. external volume | Count by `remoteParty.callType` |
| Anonymous caller share | Share of legs with `remoteParty.privacyEnabled = true` |
| App vs. desk phone usage | Count by `endpointType` |
| Recording compliance | Calls expected to be recorded where `recordingState` never reached `started`, or hit `failed` |
| Call journeys | Group legs by `callSessionId` |

</details>

<a id="derived-config-hints-from-call-events"></a>
<details>
<summary><b>Derived config hints from call events</b></summary>

`redirections[].reason` shows which **routing feature** acted on a call. It's no substitute
for a settings webhook, but it shows that a setting was **active when the call happened**. `inferred`

| `reason` | Suggests |
|---|---|
| `unconditional` | Call Forward Always was active on the redirecting party |
| `busy` | Call Forward Busy (or busy routing) |
| `noAnswer` | Call Forward No Answer |
| `unavailable` | Forward when unreachable (e.g. no registered device) |
| `timeOfDay` | Selective / time-based forwarding |
| `followMe` | Simultaneous or sequential ring ("follow me") style routing |
| `divert` | Manual divert |
| `huntGroup` / `callQueue` | Delivered via a hunt group or call queue |
| `unknown` | Not specified |

Other hints: `networkEndpointType = SINGLE_NUMBER_REACH` → SNR is active.
`endpointType = HOTDESKING_GUEST` → the user is signed in as a hot desk guest.
`executiveId` present → executive/assistant is configured.

These hints only appear **when calls happen** and say nothing about settings on idle lines.

</details>

<details>
<summary><b>Limits and caveats</b></summary>

- Only **users'** call legs. No legs for workspaces or virtual lines themselves. `docs`
- Events can arrive **out of order** or more than once. Order by `eventTimestamp` per `callId`. `docs`
- Name, number and IDs are absent when `privacyEnabled` is true. `docs`
- No call **quality** data (jitter, MOS), no SIP details, no billing or cost fields. Use CDRs (`/cdr_feed`, `/cdr_stream`) for reporting-grade data. `inferred`
- The `deleted` event doesn't support the `actorId` filter. `docs`

</details>

---

## `telephony_queue`: every step of a queue call

Events per call in a call queue. `data.eventType` tells you what happened. Requires an org
webhook and the `Queue` interest. Details: [call-queues.md](call-queues.md#telephony_queue).

<details>
<summary><b>What you get directly</b></summary>

| Field (`queueEntry.*`) | What it tells you | Use it for |
|---|---|---|
| envelope `actorId` | The queue | Per-queue views |
| `queueName`, `queueNumber` | Queue name and dialled number (DNIS) | Labels without an extra GET |
| `callId`, `callSessionId`, `origCallId` | The call, and the original call if it was replaced (callback) | Join with `telephony_calls` and wrap-up codes |
| `remoteParty.*` | Caller number, name and type | Repeat-caller detection, CRM |
| `addTime`, `removeTime` | Entered / left the queue | Wait time |
| `priority` | `highest` … `low` (premium queues) | Priority analysis |
| `bounced`, `reordered`, `mandatoryEntrance` | The call bounced off an agent, was moved in the queue, or is hearing the entrance message | Quality issues (no-answer agents) |
| `preservedWaitTime`, `addTimeInPriorityBucket`, `preservedWaitTimeInPriorityBucket` | Wait time carried over from earlier queues (ms) | True customer wait across transfers |
| `answeringAgentId`, `answeringAgentType` | Who answered: person, workspace or virtual line | Agent attribution (includes workspaces and virtual lines) |
| `answeringCallId` / `answeringNetworkCallId` | The agent's leg | Link to that agent's `telephony_calls` |

</details>

<details>
<summary><b>What each <code>eventType</code> tells you</b></summary>

| eventType | Meaning for you |
|---|---|
| `callAdded` | New call waiting. Start the wait timer. |
| `callOfferedToAgent` | An agent's phone is ringing. The call stays queued. |
| `whisperStarted` | The agent answered and hears the whisper announcement |
| `callAnsweredByAgent` | Answered: wait ends, attribute to `answeringAgentId` |
| `callBounced` | The offered agent didn't answer; back in the queue |
| `callAbandoned` | The caller hung up while waiting |
| `callEscaped` | The caller pressed the escape digit |
| `callTransferred` / `callReleased` | Left the queue by transfer / release |
| `callPromoted` / `callReordered` | Priority or position changed |
| `callUpdated` | Remote party changed (reasons: transfer, pickup, barge-in, monitoring, forward, park retrieve, unknown) |
| `callOverflowed` | The overflow policy fired, reason `size` or `time` |
| `callForwarded` | The forced-forwarding policy fired |
| `callStranded` / `callStrandedUnavailable` | No agents (at all / available); the stranded policy applies |
| `holidayPolicyApplied` / `nightPolicyApplied` | Holiday / night service applied |
| `…TreatmentCompleted` | The policy announcement finished (`EOF`) or the caller hung up first (`remoteRelease`) |

</details>

<details>
<summary><b>Derived metrics</b></summary>

All `inferred`.

| Metric | How |
|---|---|
| Wait time per call | `removeTime − addTime` (+ `preservedWaitTime` for the total customer wait) |
| Service level (e.g. 80/20) | Share of `callAnsweredByAgent` with wait ≤ threshold |
| Abandon rate | `callAbandoned` ÷ (`callAdded` − calls still waiting) |
| Overflow / night / holiday volume | Count of the policy events, by reason |
| Agent no-answer rate | `callBounced` per offered agent |
| Repeat callers | Same `remoteParty.number` within a time window |
| Calls per agent (including workspaces and virtual lines) | Count `callAnsweredByAgent` by `answeringAgentId` |

</details>

---

## `telephony_agent`: call queue agents

Agent state and queue membership. Requires an org webhook and the `Agent` interest. The
envelope `actorId` is the agent. Details: [call-queues.md](call-queues.md#telephony_agent).

<details>
<summary><b>What you get directly</b></summary>

| eventType | Fields | What it tells you |
|---|---|---|
| `join` | `joinInfo[].queueId`, `status` (`joined`/`unjoined`/`unassigned`) | Which queues the agent is currently active in. **The only config-like change you are notified about.** |
| | `allowLogoff`, `queueAutoAnswer`, `hasCxEssentials`, `skillLevel` | Per-queue agent settings: may sign off, auto-answer (Customer Assist), Customer Assist licence on the queue, skill for skill-based routing |
| `state` | `acdStateInfo.state` | `signIn`, `available`, `unavailable`, `wrapUp`, `signOut` |
| | `stateModifiedBy`, `supervisorId` | Who changed it: agent, supervisor (which one), admin, or policy |
| | `policyReason` | Why a policy changed it: `unreachable`, `no-answer`, `busy`, `other`, `wrap-up` |
| | `stateTimestamp`, `signinTimestamp`, `totalAvailableTime`, `averageWrapUpTime.value` | Time in state, shift start, availability total and wrap-up average since sign-in |
| | `wrapUpDetails.*` | Which queue and call the wrap-up belongs to (`queueId`, `queueName`, `queueNumber`, `callSessionId`, caller in `remoteParty`), and the wrap-up deadline `maxWrapUpEndTime` |
| `code` | `wrapUpCodes[]`, `callId` | Wrap-up codes the agent assigned to a call |

</details>

<details>
<summary><b>Derived insights</b></summary>

All `inferred`.

- **Live agent board:** current state per agent, time in state (`now − stateTimestamp`).
- **Shift length / occupancy:** from `signinTimestamp`, `totalAvailableTime` and state changes.
- **Auto-unavailable detection:** `stateModifiedBy = policy` with `policyReason = no-answer` → the agent missed offered calls.
- **Supervisor actions:** state changes with `stateModifiedBy = supervisor` + `supervisorId`.
- **Call disposition:** join `code` events (`callId`) with `telephony_calls` and `telephony_queue` (`callSessionId`) to get outcome per call.
- **Wrap-up code list changed:** `wrapUpChangeId` differs from the last seen value, so refresh your code list.

</details>

---

## `telephony_queueMonitoring`: live queue KPIs

Requires an org webhook and the `Queue Monitoring` interest. `actorId` is the queue.
Details: [call-queues.md](call-queues.md#telephony_queuemonitoring).

<details>
<summary><b>What you get directly</b></summary>

| Field | Wallboard tile |
|---|---|
| `queueName` | Title |
| `numCallsInQueue.value` | Calls waiting |
| `longestWaitTime.value` | Longest wait right now |
| `expectedWaitTime.value` | Expected wait for a new caller. **Missing** when no agent is available or in wrap-up, which is itself a useful alarm. |
| `averageSpeedOfAnswer.value` | Average speed of answer |
| `averageHandlingTime.value` | Average handling time |
| `numAgentsAssigned` | Agents assigned to the queue |
| `numAgentsStaffed` | Agents signed in |
| `numStaffedAgentsIdle` | Signed in, available, not on a call |
| `numStaffedAgentsUnavailable` | Signed in but unavailable |

There's **no GET endpoint** for these numbers: this webhook is the only source. `inferred`
The time units and the averaging window aren't documented. `undocumented`

</details>

---

## `telephony_agentMonitoring`: agent handling times

Requires an org webhook and the `Agent Monitoring` interest. Fires when a queue call to the
agent ends or is transferred, also for workspaces and virtual lines. `docs`

<details>
<summary><b>What you get directly</b></summary>

| Field | Meaning |
|---|---|
| `monitoringStatus.averageACDCallTime.value` | Average duration of the agent's queue calls since sign-in |
| `monitoringStatus.averageACDOutgoingCallTime.value` | The same for outgoing queue calls |

Units `undocumented`. Use it for per-agent handling time without computing it yourself.

</details>

---

## `telephony_mwi`, `telephony_conference`, `convergedRecordings`

<details>
<summary><b>What you can rely on today</b></summary>

No public payload schema exists for these three. `undocumented` What is documented:

| Webhook | Tells you | Then |
|---|---|---|
| [`telephony_mwi`](telephony_mwi.md) | The user (`actorId`) had a voicemail change: new, deleted, read or unread | `GET /telephony/voiceMessages/summary` for counts, or the message list |
| [`telephony_conference`](telephony_conference.md) | A conference was created, changed (hold, mute, participant mute or deafen…) or ended | `GET /telephony/conference` for participants and state |
| [`convergedRecordings`](convergedRecordings.md) | A call recording was created, updated or deleted, filterable by owner, location, service type and region | `GET /convergedRecordings/{id}` for details and download links |

If you capture real payloads in a test org, the fields often turn out richer than the
documentation suggests. Contributions of verified field lists are welcome.

</details>
