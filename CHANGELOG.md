# Webex API changelog

Generated automatically from [webex/webex-openapi-specs](https://github.com/webex/webex-openapi-specs) by `scripts/build_changelog.py`.
Unofficial and not affiliated with Cisco or Webex. Spec content published by Webex (Cisco), used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); excerpts are shortened and shown as diffs.
Provided as is, without warranty; may be incomplete or wrong. The [official Webex documentation](https://developer.webex.com/docs) is authoritative.
Covers every Webex API area **except Contact Center and AI Receptionist** (incl. its knowledge base endpoints).
Dates are when Webex published the spec update to GitHub (UTC), not necessarily when the API changed in production.

Legend: 🔴 breaking for existing clients · 🟡 may affect clients · 🆕 new API area.
Severity comes from [oasdiff](https://github.com/oasdiff/oasdiff), which is strict: e.g. a new enum value in a response counts as breaking, since a client may not handle it.

## Overview by day

| Day | Summary |
|---|---|
| [2026-12-18](changelog/2026-12.md#2026-12-18) | 3 new endpoints, 0 removed, 0 breaking, 5 other changes, 8 doc text changes |
| [2026-12-17](changelog/2026-12.md#2026-12-17) | 0 new endpoints, 0 removed, 12 breaking, 27 other changes, 20 doc text changes |
| [2026-12-15](changelog/2026-12.md#2026-12-15) | 4 new endpoints, 0 removed, 1 breaking, 27 other changes, 10 doc text changes |
| [2026-12-14](changelog/2026-12.md#2026-12-14) | 0 new endpoints, 0 removed, 0 breaking, 1 other changes, 0 doc text changes |
| [2026-12-08](changelog/2026-12.md#2026-12-08) | 0 new endpoints, 0 removed, 0 breaking, 0 other changes, 2 doc text changes |
| [2026-12-02](changelog/2026-12.md#2026-12-02) | 0 new endpoints, 0 removed, 0 breaking, 4 other changes, 3 doc text changes |
| [2026-11-17](changelog/2026-11.md#2026-11-17) | 2 new endpoints, 2 removed, 12 breaking, 2 other changes, 0 doc text changes |
| [2026-11-13](changelog/2026-11.md#2026-11-13) | 30 new endpoints, 0 removed, 34 breaking, 136 other changes, 169 doc text changes |
| [2026-11-12](changelog/2026-11.md#2026-11-12) | 0 new endpoints, 0 removed, 8 breaking, 967 other changes, 1 doc text changes |
| [2026-11-11](changelog/2026-11.md#2026-11-11) | 0 new endpoints, 0 removed, 561 breaking, 3353 other changes, 0 doc text changes |
| [2026-11-06](changelog/2026-11.md#2026-11-06) | 24 new endpoints, 0 removed, 0 breaking, 13 other changes, 20 doc text changes |
| [2026-11-05](changelog/2026-11.md#2026-11-05) | 0 new endpoints, 0 removed, 0 breaking, 0 other changes, 1 doc text changes |
| [2026-10-28](changelog/2026-10.md#2026-10-28) | 0 new endpoints, 0 removed, 0 breaking, 1 other changes, 2 doc text changes |
| [2026-10-27](changelog/2026-10.md#2026-10-27) | 0 new endpoints, 0 removed, 0 breaking, 1 other changes, 1 doc text changes |
| [2026-10-13](changelog/2026-10.md#2026-10-13) | 1 new endpoints, 0 removed, 0 breaking, 4 other changes, 3 doc text changes |
| [2026-10-12](changelog/2026-10.md#2026-10-12) | 0 new endpoints, 0 removed, 0 breaking, 1 other changes, 3 doc text changes |
| [2026-10-09](changelog/2026-10.md#2026-10-09) | 0 new endpoints, 0 removed, 0 breaking, 1 other changes, 1 doc text changes |
| [2026-10-05](changelog/2026-10.md#2026-10-05) | 0 new endpoints, 0 removed, 0 breaking, 8 other changes, 1 doc text changes |
| [2026-09-29](changelog/2026-09.md#2026-09-29) | 0 new endpoints, 0 removed, 0 breaking, 1 other changes, 1 doc text changes |
| [2026-09-28](changelog/2026-09.md#2026-09-28) | 9 new endpoints, 0 removed, 0 breaking, 0 other changes, 0 doc text changes |

## Monthly archive

- [2026-12](changelog/2026-12.md) — 8 upstream update(s)
- [2026-11](changelog/2026-11.md) — 13 upstream update(s)
- [2026-10](changelog/2026-10.md) — 6 upstream update(s)
- [2026-09](changelog/2026-09.md) — 14 upstream update(s)
- [2026-08](changelog/2026-08.md) — 14 upstream update(s)
- [2026-07](changelog/2026-07.md) — 11 upstream update(s)
- [2026-06](changelog/2026-06.md) — 13 upstream update(s)
- [2026-05](changelog/2026-05.md) — 12 upstream update(s)
- [2026-04](changelog/2026-04.md) — 20 upstream update(s)
- [2026-03](changelog/2026-03.md) — 9 upstream update(s)
- [2026-02](changelog/2026-02.md) — 16 upstream update(s)
- [2026-01](changelog/2026-01.md) — 21 upstream update(s)
- [2025-12](changelog/2025-12.md) — 14 upstream update(s)
- [2025-11](changelog/2025-11.md) — 9 upstream update(s)
- [2025-10](changelog/2025-10.md) — 9 upstream update(s)
- [2025-09](changelog/2025-09.md) — 23 upstream update(s)
- [2025-08](changelog/2025-08.md) — 16 upstream update(s)
- [2025-07](changelog/2025-07.md) — 11 upstream update(s)
- [2025-06](changelog/2025-06.md) — 1 upstream update(s)

# Last 30 days (since 2026-11-18)

## 2026-12-18

### Webex Admin

<details><summary>Documentation text changes (7)</summary>

- schema `HotDesk` — field `bookingEndTime` description: The**session** end time ~~of~~ **in** ~~the~~ **UTC.** ~~booking.~~ **Omitted when unavailable.** _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- schema `HotDesk` — field `bookingStartTime` description: The**device-reported session** start time ~~of~~ **in UTC. Omitted until** the ~~booking.~~ **device reports a start time.** _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `HotDesk` — field `createdTime` description: The UTC session creation time, fixed for the life of the session. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `HotDesk` — field `errorDescription` description: The error description, returned only when `status` is `error`. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- schema `HotDesk` — field `personId` description: The ~~id~~ **person** ~~of~~ **signed in to** the ~~person who initiated the hot desk session.~~ **device.** _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `HotDesk` — field `status` description: The current state of the hot desk session. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- schema `HotDesk` — field `workspaceId` description: The workspace ~~where~~ **associated with** the hot desk ~~session is active.~~ **session.** _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_

</details>

### Webex Cloud Calling

**New endpoints**

- `POST /hotdesk/sessions` — Create Session _(also in Webex Device)_
- `GET /hotdesk/sessions/{sessionId}` — Get Session _(also in Webex Device)_

**Other changes**

- `GET /hotdesk/sessions`
  - added the optional property `items/items/createdTime` to the response with the `200` status _(also in Webex Device)_
  - added the optional property `items/items/errorDescription` to the response with the `200` status _(also in Webex Device)_
  - added the optional property `items/items/status` to the response with the `200` status _(also in Webex Device)_
  - the `items/items/bookingEndTime` response's property `format` was narrowed from `none` to `date-time` for status `200` _(also in Webex Device)_
  - the `items/items/bookingStartTime` response's property `format` was narrowed from `none` to `date-time` for status `200` _(also in Webex Device)_

<details><summary>Documentation text changes (1)</summary>

- `GET /hotdesk/sessions` — description: List**pending and active** hot desk sessions. … an AND filter. _(also in Webex Device)_

</details>

### Webex Meetings

**New endpoints**

- `POST /meetingParticipants/closeCaptionControls` — Control Participant Closed Captions

<sub>Upstream updates: [d1dcb90](https://github.com/webex/webex-openapi-specs/commit/d1dcb9074afa0c7b6cb759dc10b1af28f936e462) (11:10 UTC), [2fbab35](https://github.com/webex/webex-openapi-specs/commit/2fbab35852b52840422e0024b709208b0afc9036) (11:42 UTC)</sub>

---

## 2026-12-17

### Webex Admin

<details><summary>Documentation text changes (19)</summary>

- ➕ schema `WorkspaceCreationRequest` — field `dimensions` description: Physical dimensions of the workspace, in centimeters. `width`, `length` and `height` must all be set. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `WorkspaceCreationRequest` — field `dimensions.height` description: Floor to ceiling height, in centimeters. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `WorkspaceCreationRequest` — field `dimensions.length` description: Distance from the camera wall to the opposite wall, in centimeters. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `WorkspaceCreationRequest` — field `dimensions.width` description: Width of the camera wall, in centimeters. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- schema `WorkspaceCreationRequest` — field `type` description: The type that … - Individual. * **`trainingRoom` - Classroom-style training. * `auditorium` - Large audience presentations. * `homeOffice` - Workspace in a private home. *** `other` - Unspecified. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `WorkspaceUpdateRequest` — field `dimensions` description: Physical dimensions of the workspace, in centimeters. `width`, `length` and `height` must all be set, or all be `null` to remove the dimensions. Omitting `dimensions` leaves them unchanged. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `WorkspaceUpdateRequest` — field `dimensions.height` description: Floor to ceiling height, in centimeters. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `WorkspaceUpdateRequest` — field `dimensions.length` description: Distance from the camera wall to the opposite wall, in centimeters. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `WorkspaceUpdateRequest` — field `dimensions.width` description: Width of the camera wall, in centimeters. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- schema `WorkspaceUpdateRequest` — field `type` description: The type that … - Individual. * **`trainingRoom` - Classroom-style training. * `auditorium` - Large audience presentations. * `homeOffice` - Workspace in a private home. *** `other` - Unspecified. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `Workspace` — field `dataSources` description: Whether each value was set manually by an admin or inferred by AI. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `Workspace` — field `dataSources.capacity` description: Whether `capacity` was set manually by an admin or inferred by AI. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `Workspace` — field `dataSources.dimensions` description: Whether `dimensions` was set manually by an admin or inferred by AI. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `Workspace` — field `dataSources.type` description: Whether `type` was set manually by an admin or inferred by AI. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `Workspace` — field `dimensions` description: Physical dimensions of the workspace, in centimeters. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `Workspace` — field `dimensions.height` description: Floor to ceiling height, in centimeters. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `Workspace` — field `dimensions.length` description: Distance from the camera wall to the opposite wall, in centimeters. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `Workspace` — field `dimensions.width` description: Width of the camera wall, in centimeters. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- schema `Workspace` — field `type` description: The workspace type. … - Individual. * **`trainingRoom` - Classroom-style training. * `auditorium` - Large audience presentations. * `homeOffice` - Workspace in a private home. *** `other` - Unspecified. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_

</details>

### Webex Cloud Calling

**Breaking changes**

- 🔴 `GET /workspaces`
  - added the new `auditorium` enum value to the `items/items/type` response property for the response status `200` _(also in Webex Device)_
  - added the new `homeOffice` enum value to the `items/items/type` response property for the response status `200` _(also in Webex Device)_
  - added the new `trainingRoom` enum value to the `items/items/type` response property for the response status `200` _(also in Webex Device)_
- 🔴 `POST /workspaces`
  - added the new `auditorium` enum value to the `type` response property for the response status `201` _(also in Webex Device)_
  - added the new `homeOffice` enum value to the `type` response property for the response status `201` _(also in Webex Device)_
  - added the new `trainingRoom` enum value to the `type` response property for the response status `201` _(also in Webex Device)_
- 🔴 `GET /workspaces/{workspaceId}`
  - added the new `auditorium` enum value to the `type` response property for the response status `200` _(also in Webex Device)_
  - added the new `homeOffice` enum value to the `type` response property for the response status `200` _(also in Webex Device)_
  - added the new `trainingRoom` enum value to the `type` response property for the response status `200` _(also in Webex Device)_
- 🔴 `PUT /workspaces/{workspaceId}`
  - added the new `auditorium` enum value to the `type` response property for the response status `200` _(also in Webex Device)_
  - added the new `homeOffice` enum value to the `type` response property for the response status `200` _(also in Webex Device)_
  - added the new `trainingRoom` enum value to the `type` response property for the response status `200` _(also in Webex Device)_

**Changes that may affect clients**

- 🟡 `GET /workspaces`: the `items/items/capabilities` response's property `type` changed from `array&lt;object&gt;` to `any` for status `200` _(also in Webex Device)_
- 🟡 `POST /workspaces`: the `capabilities` response's property `type` changed from `array&lt;object&gt;` to `any` for status `201` _(also in Webex Device)_
- 🟡 `GET /workspaces/{workspaceId}`: the `capabilities` response's property `type` changed from `array&lt;object&gt;` to `any` for status `200` _(also in Webex Device)_
- 🟡 `PUT /workspaces/{workspaceId}`: the `capabilities` response's property `type` changed from `array&lt;object&gt;` to `any` for status `200` _(also in Webex Device)_

**Other changes**

- `GET /workspaces`
  - added the new enum value `auditorium` to the `query` request parameter `type` _(also in Webex Device)_
  - added the new enum value `homeOffice` to the `query` request parameter `type` _(also in Webex Device)_
  - added the new enum value `trainingRoom` to the `query` request parameter `type` _(also in Webex Device)_
  - added the optional property `items/items/dataSources` to the response with the `200` status _(also in Webex Device)_
  - added the optional property `items/items/dimensions` to the response with the `200` status _(also in Webex Device)_
  - added `#/components/schemas/CapabilityMap` to the `items/items/capabilities` response property `allOf` list for the response status `200` _(also in Webex Device)_
- `POST /workspaces`
  - added the new optional request property `dimensions` _(also in Webex Device)_
  - added the new `auditorium` enum value to the request property `type` _(also in Webex Device)_
  - added the new `homeOffice` enum value to the request property `type` _(also in Webex Device)_
  - added the new `trainingRoom` enum value to the request property `type` _(also in Webex Device)_
  - added the optional property `dataSources` to the response with the `201` status _(also in Webex Device)_
  - added the optional property `dimensions` to the response with the `201` status _(also in Webex Device)_
  - added `#/components/schemas/CapabilityMap` to the `capabilities` response property `allOf` list for the response status `201` _(also in Webex Device)_
- `GET /workspaces/{workspaceId}`
  - added the optional property `dataSources` to the response with the `200` status _(also in Webex Device)_
  - added the optional property `dimensions` to the response with the `200` status _(also in Webex Device)_
  - added `#/components/schemas/CapabilityMap` to the `capabilities` response property `allOf` list for the response status `200` _(also in Webex Device)_
- `PUT /workspaces/{workspaceId}`
  - added the new optional request property `dimensions` _(also in Webex Device)_
  - added the new `auditorium` enum value to the request property `type` _(also in Webex Device)_
  - added the new `homeOffice` enum value to the request property `type` _(also in Webex Device)_
  - added the new `trainingRoom` enum value to the request property `type` _(also in Webex Device)_
  - added the optional property `dataSources` to the response with the `200` status _(also in Webex Device)_
  - added the optional property `dimensions` to the response with the `200` status _(also in Webex Device)_
  - added `#/components/schemas/CapabilityMap` to the `capabilities` response property `allOf` list for the response status `200` _(also in Webex Device)_

<details><summary>Documentation text changes (1)</summary>

- `PUT /workspaces/{workspaceId}` — description: Updates details for … `workspaceLocationId`, `floorId`, `supportedDevices`, ~~`calendar`~~ **`calendar`, `calling`** and ~~`calling`~~ **`dimensions`** fields do not … AI configuration unchanged. _(also in Webex Device)_

</details>

<sub>Upstream updates: [7ef7d93](https://github.com/webex/webex-openapi-specs/commit/7ef7d9345d7ddb6b5eacfa3be213c463cc93e6be) (09:16 UTC)</sub>

---

## 2026-12-15

### Webex Admin

<details><summary>Documentation text changes (4)</summary>

- schema `KEMKeys` — field `kemKeyValue` description: Applicable only when the ~~`lineKeyType`~~ **`kemKeyType`** is `SPEED_DIAL`. Value … `user` and `host`). _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- schema `KEMKeys` — field `sharedLineIndex` description: Shared line index … only when the ~~`lineKeyType`~~ **`kemKeyType`** is SHARED_LINE. `sharedLineIndex` … each shared line. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- ➕ schema `LineKeyTemplateAdvisoryTypes` — field `moreVoicemailAccessLinesAppearancesEnabled` description: Refine search to apply changes to devices that contain the warning "More voicemail access line appearances than the voicemail access line assigned to the owner of device". The default value is false. _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_
- schema `LineKeyType` — description: * `PRIMARY_LINE` - … via schedule-based routing.*** `VOICEMAIL_ACCESS` - Displays voicemail access lines such as call queues, hunt groups, or auto attendants that the device owner is a member of. Allows the owner to access voicemail for those features.** _(also in Webex Broadworks Calling, Webex Cloud Calling, Webex Device, Webex Meetings, Webex Messaging, Webex for UCM, Webex Wholesale)_

</details>

### Webex Cloud Calling

**New endpoints**

- `GET /telephony/config/people/{personId}/voicemailAccessLines` — Get Voicemail Access Lines for a Person
- `PUT /telephony/config/people/{personId}/voicemailAccessLines` — Update Voicemail Access Lines for a Person
- `GET /telephony/config/workspaces/{workspaceId}/voicemailAccessLines` — Get Voicemail Access Lines for a Workspace
- `PUT /telephony/config/workspaces/{workspaceId}/voicemailAccessLines` — Update Voicemail Access Lines for a Workspace

**Changes that may affect clients**

- 🟡 `GET /telephony/config/devices/lineKeyTemplates/{templateId}`: added the new `VOICEMAIL_ACCESS` enum value to the `lineKeys/items/lineKeyType/allOf[#/components/schemas/LineKeyType]` response property for the response status `200` _(also in Webex Device)_
- 🟡 `GET /telephony/config/devices/{deviceId}/layout`: added the new `VOICEMAIL_ACCESS` enum value to the `kemKeys/items/kemKeyType/allOf[#/components/schemas/LineKeyType]` response property for the response status `200` (shared schema: `LineKeyType`, also at `lineKeys/items/lineKeyType/allOf[#/components/schemas/LineKeyType]`) _(also in Webex Device)_

**Other changes**

- `GET /telephony/config/announcements`
  - the response property `announcements/items/location/allOf[#/components/schemas/LocationObject]/id` became required for the status `200`
  - the response property `announcements/items/location/allOf[#/components/schemas/LocationObject]/name` became required for the status `200`
- `GET /telephony/config/announcements/playlists/{playlistId}/locations`
  - the response property `locations/items/id` became required for the status `200`
  - the response property `locations/items/name` became required for the status `200`
- `POST /telephony/config/devices/actions/previewApplyLineKeyTemplate/invoke`: added the new optional request property `advisoryTypes/allOf[#/components/schemas/LineKeyTemplateAdvisoryTypes]/moreVoicemailAccessLinesAppearancesEnabled` _(also in Webex Device)_
- `POST /telephony/config/devices/lineKeyTemplates`: added the new `VOICEMAIL_ACCESS` enum value to the request property `lineKeys/items/lineKeyType/allOf[#/components/schemas/LineKeyType]` _(also in Webex Device)_
- `PUT /telephony/config/devices/lineKeyTemplates/{templateId}`: added the new `VOICEMAIL_ACCESS` enum value to the request property `lineKeys/items/lineKeyType/allOf[#/components/schemas/LineKeyType]` _(also in Webex Device)_
- `PUT /telephony/config/devices/{deviceId}/layout`: added the new `VOICEMAIL_ACCESS` enum value to the request property `kemKeys/items/kemKeyType/allOf[#/components/schemas/LineKeyType]` (shared schema: `LineKeyType`, also at `lineKeys/items/lineKeyType/allOf[#/components/schemas/LineKeyType]`) _(also in Webex Device)_
- `POST /telephony/config/jobs/devices/applyLineKeyTemplate`: added the new optional request property `advisoryTypes/allOf[#/components/schemas/LineKeyTemplateAdvisoryTypes]/moreVoicemailAccessLinesAppearancesEnabled` _(also in Webex Device)_
- `GET /telephony/config/locations/{locationId}/queues/{queueId}`
  - the response property `agents/items/location/allOf[#/components/schemas/LocationObject]/id` became required for the status `200`
  - the response property `agents/items/location/allOf[#/components/schemas/LocationObject]/name` became required for the status `200`
- `GET /telephony/config/operatingModes`
  - the response property `operatingModes/items/location/allOf[#/components/schemas/LocationObject]/id` became required for the status `200`
  - the response property `operatingModes/items/location/allOf[#/components/schemas/LocationObject]/name` became required for the status `200`
- `GET /telephony/config/operatingModes/{modeId}`
  - the response property `location/allOf[#/components/schemas/LocationObject]/id` became required for the status `200`
  - the response property `location/allOf[#/components/schemas/LocationObject]/name` became required for the status `200`
- `GET /telephony/config/people/me`
  - the response property `location/id` became required for the status `200`
  - the response property `location/name` became required for the status `200`
- `GET /telephony/config/people/{personId}/monitoring/availableMembers`
  - the response property `members/items/location/allOf[#/components/schemas/LocationObject]/id` became required for the status `200`
  - the response property `members/items/location/allOf[#/components/schemas/LocationObject]/name` became required for the status `200`
- `GET /telephony/config/people/{personId}/monitoring/speedDials/availableMembers`
  - the response property `members/items/location/allOf[#/components/schemas/LocationObject]/id` became required for the status `200`
  - the response property `members/items/location/allOf[#/components/schemas/LocationObject]/name` became required for the status `200`
- `GET /telephony/config/workspaces/{workspaceId}/monitoring/availableMembers`
  - the response property `members/items/location/allOf[#/components/schemas/LocationObject]/id` became required for the status `200`
  - the response property `members/items/location/allOf[#/components/schemas/LocationObject]/name` became required for the status `200`
- `GET /telephony/config/workspaces/{workspaceId}/monitoring/speedDials/availableMembers`
  - the response property `members/items/location/allOf[#/components/schemas/LocationObject]/id` became required for the status `200`
  - the response property `members/items/location/allOf[#/components/schemas/LocationObject]/name` became required for the status `200`

<details><summary>Documentation text changes (6)</summary>

- `GET /telephony/config/devices/dectNetworks/supportedDevices` — parameter `orgId` (query) description: **The ID of the organization for which to retrieve the supported DECT device type list.** _(also in Webex Device)_
- `GET /telephony/config/devices/dects/supportedDevices` — parameter `orgId` (query) description: **The ID of the organization for which to retrieve the supported DECT device type list.** _(also in Webex Device)_
- `GET /telephony/config/devices/lineKeyTemplates/{templateId}` — summary: Get ~~details~~ **Details** of a Line Key Template _(also in Webex Device)_
- ➕ schema `LocationObject` — description: Location details of the feature.
- schema `LocationObject` — field `id` description: ~~The~~ **Unique** ~~ID~~ **identifier** ~~of~~ **for** the location.
- schema `LocationObject` — field `name` description: ~~The name~~ **Name** of the location.

</details>

### Webex Device

**Breaking changes**

- 🔴 `GET /telephony/config/supportedDevices`: added the new `VOICEMAIL_ACCESS` enum value to the `devices/items/lineKeyTypeExcludeList/items` response property for the response status `200`

<sub>Upstream updates: [868ae42](https://github.com/webex/webex-openapi-specs/commit/868ae42083c94a1441c008a7a10965d5df776549) (11:33 UTC)</sub>

---

## 2026-12-14

### Webex Messaging

**Other changes**

- `(spec-wide)`: the component security scheme `bearerAuth` was added

<sub>Upstream updates: [40bbf28](https://github.com/webex/webex-openapi-specs/commit/40bbf28975762e871708cc9539f1a5839ee88104) (15:09 UTC)</sub>

---

## 2026-12-08

### Webex Cloud Calling

<details><summary>Documentation text changes (2)</summary>

- `POST /telephony/webhookInterestRegistrations` — description: Adds or updates … in the organization. **The API accepts `Workspaces` and `Virtual Lines` as actor interests, but these values do not currently control webhook event delivery.** This API is … the `spark-admin:calls_read` scope.
- schema `Interest` — field `actor` description: Actor-based interest. Set … or `actor` per ~~interest~~ entry. - `Workspaces` - ~~Enables~~ **Reserved** ~~telephony~~ **for** ~~webhook~~ **future** ~~events~~ **use;** ~~associated~~ **currently** ~~with~~ **has** ~~workspace~~ **no** ~~actors.~~ **effect.** - `Virtual Lines` - ~~Enables~~ **Reserved** ~~telephony~~ **for** ~~webhook~~ **future** ~~events~~ **use;** ~~associated~~ **currently** …

</details>

<sub>Upstream updates: [0102838](https://github.com/webex/webex-openapi-specs/commit/010283894dfb38229f32f9fafad005e66939ccb3) (19:06 UTC)</sub>

---

## 2026-12-02

### Webex Admin

<details><summary>Documentation text changes (1)</summary>

- `PUT /people/{personId}` — request body › field `addresses` description: A person's addresses.**Send an array of address objects, even for a single address.** _(also in Webex Cloud Calling, Webex Meetings, Webex Messaging)_

</details>

### Webex Cloud Calling

**Other changes**

- `POST /telephony/pstn/locations/{locationId}/numbers`
  - added the new enum value `modifyRelease` to the `query` request parameter `action`
  - added the new enum value `modifyReserve` to the `query` request parameter `action`
- `GET /telephony/pstn/locations/{locationId}/numbers/availableNumbers`
  - added the new enum value `modifyRelease` to the `query` request parameter `action`
  - added the new enum value `modifyReserve` to the `query` request parameter `action`

<details><summary>Documentation text changes (2)</summary>

- `POST /telephony/pstn/locations/{locationId}/numbers` — description: Perform number usage … with extension-only lines. **The `modifyReserve` action reserves eligible numbers so they cannot be assigned. The `modifyRelease` action removes the reserved state so the numbers can be assigned again.** Executing number actions … scope of `spark-admin:telephony_pstn_write`.
- schema `ModifyNumberAction` — description: Supported number usage … Webex Contact Center.**- `modifyReserve` — Reserve an eligible number so it cannot be assigned. - `modifyRelease` — Remove the reserved state so the number can be assigned again.**

</details>

<sub>Upstream updates: [4e5e201](https://github.com/webex/webex-openapi-specs/commit/4e5e2016a317c93b84618c4b49902be8789867d1) (06:11 UTC), [7aac62b](https://github.com/webex/webex-openapi-specs/commit/7aac62b35b6c82acb41b7d1d8b0bc656a79936a0) (16:14 UTC)</sub>

---
