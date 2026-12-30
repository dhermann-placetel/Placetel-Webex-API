# `uc_counters`

Performance counters for **Webex Calling Dedicated Instance**, the Cisco UC (CUCM-based)
offering hosted by Webex. Irrelevant for multi-tenant Webex Calling.

> Sources: [Webhook event reference](https://developer.webex.com/docs/webhook-event-reference), spec. Last checked 2026-12-30.

| | |
|---|---|
| Events | `updated`: a performance counter was updated `docs` |
| Who | Organization-wide webhook for admins `docs` |
| Scope | `wxc-dedicateduc:admin_perfmon_read` `docs` |
| Filters | `clusterName`, `hostName`, `nodeType`, `agentId` `docs` |
| Payload | `undocumented` |
