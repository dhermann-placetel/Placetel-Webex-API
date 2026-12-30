# Webex Calling webhook interest registrations

Some Calling webhook resources emit **no events at all** until an *interest* is registered,
even if a webhook for them exists. Interest registrations are a separate API under
`/telephony/webhookInterestRegistrations`, in the public spec since 2026-08-19.

> Sources: spec (`webex-cloud-calling.json`, tag *Webhook Interest Registrations*),
> [Call control guide – Interest registration](https://developer.webex.com/docs/call-control). Last checked 2026-12-30.

## Key rules

| Rule | Source |
|---|---|
| An interest **enables** emission. It isn't a filter: once registered, it applies to **all applicable webhooks in the org**, including those created by other apps. | `docs` `spec` |
| Registrations belong to the **user + client** (app) of the token. Use the same identity and app to read, renew or delete it. | `spec` `docs` |
| They **expire**: default 60 days, or a custom `duration` in days. | `spec` `docs` |
| Renew by POSTing again with **every** interest you want to keep. A POST replaces the list. | `docs` |
| Scope: `spark-admin:calls_read`, also for POST and DELETE. Admins only. | `spec` `docs` |
| Resources without an interest type (e.g. `telephony_calls`) don't need one and are always emitted. | `docs` |

## Interest values

| Interest (`resource`) | Enables webhook resource |
|---|---|
| `Agent` | `telephony_agent` |
| `Agent Monitoring` | `telephony_agentMonitoring` |
| `Queue` | `telephony_queue` |
| `Queue Monitoring` | `telephony_queueMonitoring` |
| `Hook Status` | `telephony_hookstatus` (see below) |
| `Services` | `telephony_services` (see below) |

| Interest (`actor`) | Effect |
|---|---|
| `Workspaces`, `Virtual Lines` | Accepted, but **no effect yet**. Reserved for future use. `spec` `docs` |

Each entry sets exactly one of `resource` or `actor`. `spec`

## API

| Method | Purpose | Body / response |
|---|---|---|
| `POST /telephony/webhookInterestRegistrations` | Create or replace | `{"interests":[{"resource":"Queue"}, …], "duration": 30}` → `204` |
| `GET /telephony/webhookInterestRegistrations` | Read | `{"interests":[…], "expiresAt":"…"}` |
| `DELETE /telephony/webhookInterestRegistrations` | Remove | Send `Content-Type: application/json` with an empty body → `204` |

After a DELETE, a GET returns `400` with "Webhook Interest registration not found." `docs`

## Operating it

- Run a scheduled job (e.g. weekly) that POSTs the full interest list, then reads
  `expiresAt` to confirm.
- If deliveries for queue resources stop, check the interest registration before anything
  else. Webex's troubleshooting list includes expired interests. `docs`
- Interests are org-wide, so **coordinate with other apps** in the same org. Deleting
  "your" registration doesn't remove theirs, but removing interests can affect what other
  webhooks receive. `docs` `inferred`

## Undocumented resources

`telephony_hookstatus` and `telephony_services` appear **only** as targets of the
`Hook Status` and `Services` interests. Neither the webhook resource list in the spec nor
the event reference documents them: no events, filters or payload. `undocumented`

From the names, *hook status* probably means a phone's on-hook/off-hook state and
*services* probably means changes to call services such as forwarding or DND. That is
**speculation**: test in a lab org, or ask Webex developer support, before building on them. `inferred`
