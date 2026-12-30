# Call queue webhooks

Four resources cover Webex Calling **call queues** (including Customer Assist queues):

| Resource | Answers the question | Typical use |
|---|---|---|
| [`telephony_agent`](#telephony_agent) | What is each agent doing? | Agent state boards, wrap-up tagging |
| [`telephony_agentMonitoring`](#telephony_agentmonitoring) | How long are an agent's queue calls? | Agent performance |
| [`telephony_queue`](#telephony_queue) | What happens to each call in the queue? | Real-time queue views, per-call reporting |
| [`telephony_queueMonitoring`](#telephony_queuemonitoring) | How is the queue performing right now? | Wall boards (waiting calls, wait times, staffing) |

> Sources: [Call control guide – Telephony webhooks, Interest registration, Webhook payload schemas](https://developer.webex.com/docs/call-control),
> [Webhook event reference](https://developer.webex.com/docs/webhook-event-reference). Last checked 2026-12-30.

## Common to all four `docs`

| | |
|---|---|
| Webhook event | `updated` (or `all`). The detail is in `data.eventType`. |
| `ownedBy` | `org` (Service Apps can only use org-level webhooks) |
| Scope | `spark-admin:calls_read` |
| **Interest registration** | **Required.** Without it nothing is emitted. Interest values: `Agent`, `Agent Monitoring`, `Queue`, `Queue Monitoring`. See [interest-registrations.md](interest-registrations.md). |

Setup steps:
1. Create an org-level webhook.
2. Register the matching interest.
3. Schedule a job that renews the interest before it expires (default 60 days). `docs`

Webex's own walkthrough (a queue metrics app) uses a Service App with
`spark-admin:telephony_config_read`, to list queues via `GET /telephony/config/queues`, plus
`spark-admin:calls_read` for the webhooks. It then matches the webhook `actorId` (the
queue ID) to the queue list to show names. `docs`

---

## `telephony_agent`

Filters: `actorId`, and `actorType` (`PEOPLE`, `PLACE`, `VIRTUAL_LINE`). `docs`
The envelope `actorId` is the agent.

| `data.eventType` | Fires when | Key payload |
|---|---|---|
| `join` | The agent joins or leaves a queue | `joinInfo[]`: `queueId`, `status` (`joined` / `unjoined` / `unassigned`), `allowLogoff`, `queueAutoAnswer`, `hasCxEssentials`, `skillLevel` |
| `state` | The agent's ACD state changes | `acdStateInfo`: `state` (`signIn`, `available`, `unavailable`, `wrapUp`, `signOut`), `stateModifiedBy` (`agent`, `supervisor`, `admin`, `policy`), `supervisorId`, `policyReason` (`unreachable`, `no-answer`, `busy`, `other`, `wrap-up`), `wrapUpDetails`, `stateTimestamp`, `signinTimestamp`, `totalAvailableTime`, `averageWrapUpTime.value` |
| `code` | The agent enters wrap-up codes | `wrapUpCodes[]` (strings), `callId` |

`wrapUpDetails` contains: `queueId`, `queueName`, `queueNumber`, `callSessionId`,
`wrapUpChangeId` (changes when the list of available codes changes), `maxWrapUpEndTime`,
`remoteParty`. `docs`

Replaces polling of the agent's state, e.g. `agentACDState` in
`GET /telephony/config/people/me/settings/queues`. `inferred`

## `telephony_agentMonitoring`

Filters: `actorId`, `actorType`. `docs` Fires when a queue call to the agent ends or is
transferred. Also emitted for workspaces and virtual lines, without an actor interest. `docs`

| Field | Meaning |
|---|---|
| `monitoringStatus.averageACDCallTime.value` | Average queue call time since the last sign-in |
| `monitoringStatus.averageACDOutgoingCallTime.value` | The same for outgoing queue calls |

Units aren't stated in the guide. The examples suggest seconds or milliseconds; verify. `undocumented`

## `telephony_queue`

Filter: `actorId` (the queue). `docs` One event per step a call takes in the queue.

| Group | `data.eventType` values |
|---|---|
| Entering / moving | `callAdded`, `callOfferedToAgent`, `callBounced`, `callPromoted`, `callReordered`, `callUpdated`, `whisperStarted` |
| Leaving | `callAnsweredByAgent`, `callAbandoned`, `callReleased`, `callTransferred`, `callEscaped`, `callStranded`, `callStrandedUnavailable` |
| Policies | `callForwarded`, `callOverflowed`, `holidayPolicyApplied`, `nightPolicyApplied` |
| Announcement done | `callForwardedTreatmentCompleted`, `callOverflowedTreatmentCompleted`, `callStrandedTreatmentCompleted`, `callStrandedUnavailableTreatmentCompleted`, `holidayPolicyTreatmentCompleted`, `nightPolicyTreatmentCompleted` |

Most events carry a **`queueEntry`** object: `docs`

| Field | Meaning |
|---|---|
| `callId`, `callSessionId` | Call identifiers. `callSessionId` links to `telephony_calls`. |
| `origCallId` | Only when the call ID changed (e.g. callback replaced the call) |
| `queueName`, `queueNumber` | Queue name and dialled number |
| `remoteParty` | Caller (same structure as in `telephony_calls`) |
| `addTime`, `removeTime` | Entered / left the queue |
| `priority` | `highest`, `high`, `medium`, `low` (premium queues only) |
| `bounced`, `reordered`, `mandatoryEntrance` | Flags, present only when true |
| `preservedWaitTime`, `addTimeInPriorityBucket`, `preservedWaitTimeInPriorityBucket` | Wait time carried over (ms) |
| `answeringAgentId`, `answeringAgentType` | Who answered (only when answered) |
| `answeringCallId` / `answeringNetworkCallId` | The agent's call leg (non-distributed / distributed calls) |

Reason values used by some events: `docs`
- `callUpdated`: `Call Transferred`, `Call Picked-Up`, `Call Barged-In`, `Call Monitored`, `Call Forwarded`, `Call Park Retrieved`, `Unknown`
- `callOverflowed`: `size` or `time`
- `…TreatmentCompleted`: `EOF` (announcement finished) or `remoteRelease` (caller hung up first)

## `telephony_queueMonitoring`

Filter: `actorId` (the queue). `actorType` is always `CALL_QUEUE`. `docs`

| Field | Meaning |
|---|---|
| `queueName` | Queue name |
| `monitoringStatus.numCallsInQueue.value` | Calls currently waiting |
| `monitoringStatus.longestWaitTime.value` | Longest current wait |
| `monitoringStatus.expectedWaitTime.value` | Expected wait. **Absent** when no agent is available or in wrap-up. |
| `monitoringStatus.averageSpeedOfAnswer.value` | Average time to answer |
| `monitoringStatus.averageHandlingTime.value` | Average handling time |
| `monitoringStatus.numAgentsAssigned` / `numAgentsStaffed` | Agents assigned / signed in |
| `monitoringStatus.numStaffedAgentsIdle` / `numStaffedAgentsUnavailable` | Signed-in agents idle / unavailable |

Note the shape: the counts of calls and times are objects with a `value` field, while the
agent counts are plain integers. `docs`

**There is no public GET endpoint for these live queue metrics.** This webhook is the only
API source for them. `inferred` (we found no equivalent in the spec)
