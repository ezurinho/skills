---
name: robottino-campaigns
description: Load leads into Robottino outbound phone/SMS campaigns from a file, spreadsheet, CRM or database, start and pause campaigns, follow lead statuses and results. Use when importing contacts to call, building a lead pipeline into Robottino, or reporting on campaign progress.
---

# Robottino campaigns and leads

A **campaign** (phone or SMS) calls or texts the leads of its **lists**. Campaigns are created and configured in the
portal; the API loads leads, starts/pauses and reads results.

## Steps

1. `GET /v1/campaigns` – find the campaign (id, kind, mode, active, leadsToCall).
2. `GET /v1/lists?campaignId=…` or `POST /v1/lists` – the list to fill (`skipDuplicates` avoids a number twice).
3. `POST /v1/lists/{id}/leads` – add leads in batches (read the spec for the batch limit): each lead has `phone` and
   optional `data` (`firstName`, `lastName`, `address`, `postalCode`, `city`, `province`, `country`, `vatNumber`,
   `note1`…`note6`). Numbers in E.164 or national (read in the account's country).
4. `PATCH /v1/campaigns/{id}` with `{ "active": true }` to start, `false` to pause. A campaign out of leads restarts by
   itself when new leads arrive; out of credit it stops (`pauseCause`).
5. Follow progress: `GET /v1/leads?listId=…&status=…`, `GET /v1/leads/{id}`; outcomes also arrive by webhook
   (`operator.call_outcome`).

## Importing from a CSV / spreadsheet

- Normalise phone numbers first; drop empty or invalid ones and report them to the user.
- Map columns to the lead fields above; put anything else in `note1`…`note6`.
- Send in batches, handle `validation` errors per lead (`details` names the fields), and print a summary
  (added / duplicates / invalid).
- Confirm with the user before activating a campaign: calls and SMS cost credit.

## Updating and removing leads

`PATCH /v1/leads/{id}` (data, status where allowed), `DELETE /v1/leads/{id}`.
