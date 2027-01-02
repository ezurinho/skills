---
name: fedex-inbound-tally
description: Tally FedEx invoice charges for shipments whose RECIPIENT address is in a given city (default WOODS CROSS, UT — Med Water Systems' dock) and produce an Excel workbook with the per-tracking breakdown, rollups, and validation. Use whenever the user provides a FedEx invoice PDF and asks for the inbound total, the Woods Cross total, or a shipping breakdown spreadsheet.
---

# FedEx inbound tally

Turns a FedEx invoice PDF into: (1) a single total for shipments **delivered to** a target city, and (2) an Excel workbook the user can download.

Default target city is **WOODS CROSS** (Med Water Systems, 2262 S 1200 W STE 101, WOODS CROSS UT 84087-2564). Shipments *to* that address are inbound freight; shipments *from* it are outbound and must be excluded.

## Run it

```bash
python scripts/fedex_inbound_tally.py "<invoice.pdf>"
```

Useful options:

- `--city "WOODS CROSS"` — target city (default). Matching is case-insensitive and whitespace-tolerant.
- `--zip 84087` — also require this ZIP prefix in the recipient block (guards against same-named cities).
- `-o "<output.xlsx>"` — output path. Default: `FedEx <invoice-no> <city> inbound.xlsx` next to the PDF.

Needs `pdfplumber` and `openpyxl` — `pip install pdfplumber openpyxl` if the import fails.

**Do not substitute pypdf.** Its text visitor emits each column as a single text object (rows are
unrecoverable), and its layout mode runs long sender names straight into the recipient column with
no separator — which misattributes sender text to the recipient while every total still
reconciles. That is a silent wrong answer, the one failure this tool must not produce.

If Python is unavailable, use the Node fallback (`node scripts/fedex_inbound_tally.mjs
"<invoice.pdf>" out.csv`, needs `npm install pdfjs-dist`) — same logic, but emits CSV, not xlsx.

## Validation gate — do not skip

The script prints a `VALIDATION` block and writes a Validation sheet. Before reporting any number to the user, confirm all four checks say `OK`:

1. Parsed shipment count == the count on the invoice's `Total FedEx Ground` line.
2. Sum of every parsed shipment's `Total Charge` == `TOTAL THIS INVOICE`.
3. Zero blocks missing a Total Charge.
4. Zero blocks with an unparsed recipient address.

The script exits non-zero if any check fails. **If a check fails, do not report a total** — say which check failed and show the numbers. A near-miss total is worse than no total, because it looks right.

## Report to the user

State the total, the matched shipment count out of the invoice total, the invoice number/date, and the workbook path. Then note the billing-type split (Prepaid / Bill Recipient / Bill Third Party / Rebill) so they can subtract categories they don't want, and give them the file to download.

## How the parse works (for repair, if a future invoice breaks it)

FedEx detail rows print **Sender and Recipient side by side on the same text line**. Plain text extraction merges the two columns and is unusable — every row would look like it contains the target city. The parse is positional:

- Each shipment block runs from one `Tracking ID` line to the next.
- On that line, the x-positions of the literal words `Sender` and `Recipient` (≈184 and ≈309 pt) define the column boundaries; the charge column starts at `Transportation Charge` (≈430 pt). Recipient cells are those with `recipient_x - 3 <= x < charge_x`.
- **The `Ship Date:` line appears *above* the `Tracking ID` line.** Take the most recent ship date seen *before* the block starts, or every date lands on the wrong shipment.
- Stop collecting recipient rows at page furniture or the next block (`Ship Date:`, `Page`, `Invoice Number`, `... Subtotal`, `Total FedEx`, `Original Address`, section headers) — otherwise footers and summary lines bleed into the address and cause false matches.
- Match on the **recipient column only**. On return labels FedEx often prints the Woods Cross account address in the *Sender* column too, so "city appears somewhere in the block" over-counts badly.
- A block starts only on a cell that is exactly `Tracking ID` (optionally with the number merged onto it). The adjustment notes carry a `Tracking ID:` line — with the colon — that is not a shipment and inflates the block count if matched.

Requires a text-based PDF. A scanned/image invoice yields zero blocks — say so rather than guessing.
