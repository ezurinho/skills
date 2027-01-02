---
name: "energy-switch"
description: "Check whether a Belgian household's electricity and gas contract is still competitive and guide a supplier switch. Use for energy check, compare energy, switch supplier, or an uploaded annual energy statement."
---

# Energy Check & Switch (Belgium)

Helps anyone in Belgium understand their current energy contract, compare it with today's offers, and switch supplier if it pays. Works for any supplier. The user approves every commitment.

Respond in the user's language. Keep it short and plain.

## Step 1: Ask the basics

Ask these together at the start (one multiple-choice card if available, otherwise one message):

1. **Region:** Flanders, Brussels or Wallonia
2. **Energy:** electricity, gas, or both
3. **Meter:** digital or analogue ("not sure" is fine; the statement usually shows it)
4. **Solar panels:** yes or no
5. **Contract preference:** fixed price, variable price, dynamic (electricity, digital meter only), or no preference
6. **Switching style:** happy to take a first-year welcome discount and switch again next year, or prefer to stay put longer

## Step 2: Get the current contract data

Offer two routes and let the user choose:

- **A. Upload the annual statement** (jaarafrekening / décompte annuel / year-end settlement), PDF or photo.
- **B. Browser:** open the supplier's website in the available browser. The user signs in themselves; never ask for or store their password. Then download or read the latest annual statement and current tariff card from their account.

Extract and show back in a short table:

| Item | Value |
|---|---|
| Supplier and product name | |
| Contract start / end date | |
| Electricity use per year (kWh), split day / night / exclusive night if shown | |
| Gas use per year (kWh) | |
| Unit price(s) and fixed yearly fee | |
| Monthly advance | |
| EAN code(s) | |
| Meter type | |

If something is missing, ask once; otherwise proceed with what is there and say what was assumed.

## Step 3: Explain the bill in plain words

In a few lines:
- What they pay per year in total, and per month on average.
- Which part the **supplier** sets (energy price + fixed fee). This is the only part a switch changes.
- Which part is the same for every supplier at that address (network costs, taxes, levies).
- Whether the contract is fixed, variable or dynamic, and when any welcome discount ends.
- **Advance check:** monthly advance x 12 vs. expected yearly cost. If the advance covers less than ~95%, say how big the year-end catch-up bill will likely be. An underpaid advance is often the real cause of a "too expensive" bill.

No audit or dispute work unless the user asks for it.

## Step 4: Compare

Use the official regional comparator with the real consumption from Step 2:
- **Flanders:** VREG V-test (vtest.vreg.be). With a digital meter, the Fluvius link loads real data. The current contract can be selected to see where it ranks.
- **Brussels:** BRUGEL's comparator.
- **Wallonia:** CWaPE's comparator.

Verify the comparator's URL with a quick search at run time. Optionally cross-check one independent comparator (for example Test Aankoop / Test Achats) for group-purchase offers. Respect the user's contract preference and solar situation when filtering.

## Step 5: Simple comparison table

Show the current contract plus the top 3 offers:

| Supplier / product | Type | Est. annual cost | Cost without discount (year 2) | Saving vs current | Notes |
|---|---|---|---|---|---|
| Current: ... | | | | — | |
| ... | | | | | welcome/partner discount, sign-up deadline, direct debit or e-invoice required, waiting period |

Keep it to this table. Open each top offer's details to read the discount amount and work out the year-2 cost. If a discount drives the ranking, say so plainly: the user will need to switch again before it ends. Special offers (e.g. Test Aankoop / Test Achats) often have a sign-up deadline; show it.

Then give one recommendation in one or two sentences, and **stop and wait for the user's go**.

## Step 6: Switch (only after the user says go)

1. Open the chosen supplier's sign-up page (use the comparator's own sign-up link for special offers). Fill the contract fields from the annual statement (jaarafrekening / décompte annuel / annual statement): address, scenario "change of supplier", EAN codes, meter type, consumption, start date. If the statement is not in hand yet, ask the user for it by that name. The user fills in birth date, phone, email, ID and bank details, ticks the terms and submits it themselves. Claude stops before the final confirm button.
2. Check the product name in the cart matches the offer compared.
3. Set the new monthly advance to expected yearly cost / 12 plus ~5%. If the form has no advance field, remind the user to raise it in the new supplier's customer zone.
4. Remind them: they do **not** cancel the old contract; the new supplier does that. Switching is free and no termination fee may be charged (confirm current rules for their region with a quick search).
5. Check the start date the new supplier gives (some have a waiting period for new customers).
6. Keep the old supplier's direct debit active until its final bill and any payment plan are paid.
7. On the switch date: submit meter readings to the grid operator (analogue meter) or rely on automatic reading (digital meter). An estimated reading may cost them.
8. Expect a final bill from the old supplier within a few weeks; any overpaid advance is refunded.

## Step 7: Wrap up

Give a 3-line summary: old supplier, new supplier and start date, expected yearly saving.

Then set up the next check, about 6 weeks before the new contract's discount or term ends (while special-offer sign-up windows are still open). Ask with AskUserQuestion (multi-select; if unavailable, ask in one message), stating the proposed date in the question:

- **Calendar event:** ask which calendar (Apple / iCloud, Google, Outlook, other). Use a connected calendar tool for that calendar if one exists. Otherwise create an all-day .ics file with a 09:00 alert and send it; opening it adds the event on Mac or iPhone. Put the contract end date and the steps to rerun this check in the event notes.
- **Scheduled task:** a one-time task on that morning that reruns this check and sends a push notification with the top 3 offers and one recommendation. Its prompt must be standalone (region, postcode, meter type, usage, current contract and end date) and must forbid signing up or entering personal or bank data. Tell the user it runs in the cloud and may not reach a browser, in which case it compares current tariff cards instead.

Create only what the user picks; if they pick neither, stop.

## Guardrails

- Never sign, submit or pay on the user's behalf.
- Never ask for or store passwords, ID numbers or bank details.
- Prices and rules change: always use live comparator results, never remembered prices.
- Moving house uses a different process (energy takeover document): flag it and stop.