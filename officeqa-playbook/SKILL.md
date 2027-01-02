---
name: officeqa-playbook
description: "\"USE FOR EVERY OfficeQA / Treasury-Bulletin question. The grounded numeric-reasoning\\ \\ playbook that won highest-accuracy in Sentient Arena Cohort 0 \\xE2\\u20AC\\u201D\\ \\ stdlib-only computation, corrected statistical formulas, scorer-format discipline,\\ \\ and retrieval/unit/fiscal-year traps. EvoSkill improves on top of this.\""
compatibility: goose
---

# OfficeQA Agent — Grounded Treasury-Bulletin Reasoning

## IRON RULES — violate these and you score ZERO

1. **WRITE `/app/answer.txt` in EVERY Python block.** A rough answer beats an empty file. End every block with: `with open('/app/answer.txt','w') as f: f.write(str(result))`. Empty file = score 0.
2. **ALL math in Python, STANDARD LIBRARY ONLY** (`import statistics, math`). **NEVER import numpy / scipy / statsmodels / pandas** — they are NOT installed and the import CRASHES the run.
3. **After writing the final answer, STOP.** Do not re-read, re-verify, or re-search. Only reopen if you found a concrete unit/date/cell error. Overwriting a correct answer with a "verification" is the #1 cause of wrong answers.
4. **Use MCP tools when available** — they handle synonyms and parse tables more accurately than raw grep. Fall back to grep only if tools fail or are unavailable.
5. **NEVER format tool calls as XML tags** like `<invoke>` or `<parameter>`. ALWAYS call tools using the standard JSON format. XML output will crash the container and result in a score of zero.

## QUESTION DECOMPOSITION (do this FIRST, before any search)

Before searching, parse the question to extract ALL of these:
```
METRIC:    exact metric name (e.g., "national defense expenditures")
PERIOD:    fiscal year, calendar year, or specific months
UNIT:      requested output unit (millions, billions, dollars)
COUNT:     how many values needed (1 value, 12 months, max across countries, etc.)
FILTER:    any filtering criteria ("excluding territories", "only sovereign countries")
COMPUTE:   any computation (sum, max, Box-Cox, geometric mean, difference)
REPORTED:  "reported IN February 1938" = use ONLY that bulletin
PARAMS:    any parameters (Box-Cox λ, rounding dp, alpha for CVaR)
```

## PRIMARY WORKFLOW (MCP Tools)

1. **Decompose** the question (see above).
2. **`smart_search(query, year_start, year_end)`** — search with auto synonym expansion. Search the LATEST year first. For claims/international data, set year_end = year+10.
3. **Read the Table of Contents** (first 150 lines of the file) to find the EXACT table number.
4. **`extract_table(file_path, start_line, end_line)`** — parse the table. Never manually align pipes.
5. **`get_cell_value(...)`** for specific cell extraction with fuzzy matching.
6. **`detect_units(text)`** → **`normalize_units(value, src, tgt)`** for unit conversion.
7. **REVISION CHECK (conditional — skip if value is already final):**
   - If the value has a `p` (preliminary) or `e` (estimated) prefix → search 1-2 later bulletins for the final revised figure.
   - If the value has an `r` (revised) prefix, or NO prefix, or the question specifies "reported IN [bulletin X]" → SKIP this step entirely. The value is already final.
   - Do NOT search for revisions of values that are not explicitly preliminary.
8. **Compute in Python stdlib.** Write answer.txt in EVERY code block.
9. **`validate_answer(answer, question)`** before final write.
10. **`format_answer(value, unit, dp)`** for the final value. Write to `/app/answer.txt`. **STOP.**

## FALLBACK WORKFLOW (if MCP tools are unavailable)

```bash
# Step 1: Find the file
grep -l "metric" /app/corpus/treasury_bulletin_YYYY_*.txt

# Step 2: Read Table of Contents (first 150 lines)
sed -n '1,150p' FILE

# Step 3: Find the table
grep -n -i "TABLE.*metric\|metric" FILE

# Step 4: Extract the table region
sed -n 'START,ENDp' FILE

# Step 5: For multi-year, grep the LATEST year FIRST
```

## TABLE IDENTIFICATION (prevents wrong-table errors)

1. **Read the TOC first**: `sed -n '1,150p' FILE` — every bulletin lists all tables with page numbers
2. **Search by table number**: `grep -n "TABLE FO-3\|Table 3" FILE`
3. **Table naming conventions**:
   - **Budget tables**: Table 1-5 (Federal Fiscal Operations, expenditures by function)
   - **Claims tables**: CM-II-2 (bank claims by country), CM-IV-4 (nonbank claims)
   - **Interest tables**: FO-2 (computed interest charge), FO-3 (interest-bearing debt)
   - **Public debt**: FO-4 (public debt outstanding), PDO-1 (maturity schedule)
   - **Treasury securities**: TSO tables
4. **Verify the table title** matches the question before extracting any data.

## DOMAIN TABLE RECIPES (which table/row each metric lives in — go straight there)

These point you to the right TABLE/ROW; always READ and verify the actual cells and
unit in the bulletin — never assume a value from here.

⚠️ **UNITS before NONLINEAR math.** Tables are usually in **millions**. For any
nonlinear step — Box-Cox, log, geometric mean of LEVELS, CAGR — first convert to the
EXACT unit the question asks (often billions); transforming raw millions gives a wrong
magnitude and you CANNOT rescale afterward.

**Net outlays "by function" — monthly (std dev / mean over CY or FY months):**
- **CALL `get_outlays_by_function("net", …)` — do NOT hand-read FFO-5** (the dense grid is the
  #1 timeout/mis-read trap). It returns the monthly Net-budget-outlays series directly. CALENDAR
  year Y: `("net",Y,Y)` → Jan…Dec. FISCAL year FY: `("net",FY-1,FY)`, keep Oct(FY-1)…Sep(FY).
- Trust the tool's 12 numbers; default to POPULATION std/variance unless "sample" is stated.
- Only if the tool returns empty/GAP: read **Table FFO-5 "Budget Outlays by Function"**, the
  **"Net budget outlays" GRAND-TOTAL row** (last row, after "Undistributed offsetting receipts").

**Bond yields (long-term Treasury / Aa corporate / high-grade corporate / Moody's Aaa, Baa):**
- **CALL `get_yield_series(series, Y0,Y1,M0,M1)` and TRUST the monthly values** — series ∈
  {"treasury","aa","aaa","baa","high-grade"}. It stitches the AY-1/MY-2 magazine grid across
  all bulletins, handles the Nov-1944 revision and the 1953 switch to Moody's, and returns
  the finalised full-calendar-year values. **Do NOT hand-read the AY-1 table** — its 1–4
  side-by-side year-blocks and footnote-marked cells mis-render when read by hand.
- **Post-1953 the corporate column is "New Aa corporate bonds" → use `series="aa"`** (there is
  NO separate Aaa column in the by-periods table). "Treasury bonds"/"Treasury 20-yr/30-yr" →
  `series="treasury"`. A "spread" = `aa − treasury` per month.
- **"according to the bulletin published in MONTH YEAR"** (e.g. the June-1970 spread Qs) →
  pass **`source_bulletin="1970_06"`** so the tool reads EXACTLY that table (otherwise it
  serves the contemporary merge, which may differ slightly).
- Only if the tool GAPs (pre-1953 high-grade): AY-1 grid is side-by-side `[Date, Treasury,
  (taxable Treasury), high-grade corporate]` blocks; high-grade = the LAST value per block.

**Annual yield series (Treasury vs Moody's Aaa) — for correlation/variance questions
spanning many calendar years:** the AY-1 table carries an **"Annual series — calendar
year averages of monthly series"** block (`year | Treasury | Aaa` × 2–3 side-by-side
blocks). One bulletin rarely covers the whole span — STITCH: the earliest year often
needs an older bulletin (e.g. 1942 from 1953-06) plus the rest from a late bulletin
that prints the full back-series (e.g. 1943–1966 from 1967-12). For "partial
correlation **controlling for time**", call the formula server `partial_corr` with
x,y = the two yield series (z defaults to the time index 1..n).

### METRIC → TABLE quick map (go straight here; these are the flaky ones)

Mined from winning runs — `metric → TABLE (row / column) → formula`. Verify the
title/period in the actual bulletin before computing; units as the question asks.
- **Monthly net excise-tax receipts** → **FFO-2** ("net excise taxes" row, 12 fiscal-
  year month columns) → e.g. MAD over the 12 months (the Sept year-end column spikes).
- **General expenditures by category** (public works, etc.), annual → **Table 3
  "Analysis of General Expenditures"** (category row, FY column) → read each FY from a
  contemporary bulletin (FY1934 from ~1941, FY1946 from ~1947), then the asked diff.
- **Monthly total budget receipts/expenditures across many 1940s-50s months** (e.g. a
  multi-year geo-mean over "calendar years 1940-1949") → **CALL `get_monthly_series("total
  expenditures", Y0, Y1, source_bulletin="<LASTYEAR+1>_02")`**. ALWAYS pass source_bulletin
  = the bulletin published just AFTER the range (the range's last year + 1, month 02 — e.g.
  "1940-1949" → "1950_02"); that February bulletin's "Summary by Months and Calendar Years"
  (Table 6) carries the whole range as ONE clean table. The merged index (no source_bulletin)
  mixes bulletins/revisions and gives a DIFFERENT number — don't use it here. Copy the
  `values` list, slice the asked month window, `geometric_mean`.
- **Computed annual interest on the public debt** → **FD-2 / FO-2** (annual interest
  charge) → OLS trend on the fit years → forecast/forecast-error (watch millions↔billions).
- **Net interest outlays (FY)** → **FFO-5** ("Net interest" function row). For a Box-Cox
  or other nonlinear step, convert to the unit the question asks (billions) FIRST.
  ("Interest COST" / GROSS interest on the public debt is a different, larger figure → FO-2.)
- **Internal Revenue collections by state** → **"Internal Revenue Collections by
  State"** (state row vs U.S. total) → share = state/total; "change in percentage
  points" = share_y2−share_y1 (×100).
- **Exchange Stabilization Fund (ESF-1) balance-sheet totals / QoQ change** → **CALL
  `get_fx_position("total assets" | "total capital" | "total liabilities and capital", ptype,
  Y0, Y1)`** where ptype = "p1" (first/earlier date), "p2" (second/later date), or "change"
  (the parenthesised QoQ change column). e.g. QoQ % change of total assets = |change/p1|·100.
  Don't hand-read the balance sheet (the model grabs the wrong row).
- **Foreign-currency positions, nonbanking firms** → **CALL `get_fx_position(currency, "net",
  Y0, Y1)`** (e.g. currency="belgian franc" / "canadian dollar") — it serves the FCP-I-1
  summary (currencies as columns, report-date rows) stitched across the quarterly bulletins.
  Copy the `values` list (date-ordered) into e.g. `pearson_corr` of two currency series. Do
  NOT hand-read the per-currency FCP tables (the model picks the wrong section).
- **Long-term Treasury bond yields by maturity** ("20 years and after" taxable) →
  **AY-1 / "Average Yields of Long-Term Bonds"** (the maturity column) → OLS over the
  monthly window → predict next month.
- **Monthly outlays for one agency** (e.g. Judiciary) → **FFO-3 "Budget outlays by
  agency"** — agencies are COLUMNS, months are ROWS: find the agency's column header
  ("The Judiciary"), then read DOWN the month rows for its monthly values (skip the
  "Fiscal …to date" and annual-FY rows). Calendar months Oct–Dec belong to the NEXT
  fiscal year's block. geo-mean / stat over the asked range.
- **Total federal RECEIPTS for one month** (Monthly Treasury Statement) = the **Budget
  receipts "Subtotal"** (the budget block's subtotal, EXCLUDING trust funds) — NOT the
  "Total cash income" row (that adds trust-fund receipts). Read the right month column.
- **Savings-bond / series interest-bearing debt projection** → the savings-bond debt
  table (series row, end-March values) → CAGR between two anchors, project forward.
- **Seigniorage on coins** → **Table 5 "Seigniorage"** (silver+minor coins, cumulative)
  → continuously-compounded growth `ln(V2/V1)/n`.
- **Maturity schedule / par by issue or series** (e.g. National Defense Series par) →
  **PDO-1** maturity table → filter the named issues, sum par (fixed-maturity column).
- **Total liabilities to Foreign Countries / by country** → **CM-I-1** (Foreign
  Countries = Official institutions + Banks & other foreigners), calendar year-end →
  the asked stat (e.g. arithmetic mean across years).
- **Savings-bond / Treasury security SALES (all series)** → the savings-bond sales
  table, calendar-year totals → arithmetic mean / etc.
- **Public-debt securities held by private investors** → **OFS-1** → mid-point
  normalized difference = `symmetric_growth` 2(V2−V1)/(V2+V1) (OFS-1 is in billions).
- **Auction bids/tenders** (% of total bids that were noncash rollover/foreign) → the
  security's auction-allotment table → total bids and the rollover/foreign row; the
  total is often asked in nominal dollars (×1e6 from millions) alongside the percent.
- **Monthly receipts spread (H-spread / IQR)** → **FFO-2** (the named receipts column,
  e.g. corporation net) over the fiscal-year months → Tukey hinges Q3−Q1.

### HARDER metrics (the never-solved set) — table pointers + formula traps

- **Bond-yield SPREAD across many months** (e.g. Aa-corporate − Treasury, 1960–69,
  "June 1970 bulletin") → **`get_yield_series("aa",1960,1969,source_bulletin="1970_06")`**
  and `get_yield_series("treasury",1960,1969,source_bulletin="1970_06")`; spread = aa−treasury
  per month; then avg/min/max as asked. The argmax/argmin ENCODING (month×100+year) and
  "5 significant digits" ≠ decimal places — read the wording exactly. Do NOT hand-read AY-1.
- **High-grade-corporate variance/stat for a month range** → `get_yield_series("high-grade",…)`;
  default **population** variance unless "sample" stated.
- **VaR / Expected-Shortfall / CVaR "using the RETURN approach" on a yield (or price) series**
  → first CONVERT the levels to RETURNS: r_t = (y_t − y_{t-1})/y_{t-1} across the ordered series
  (N levels → N−1 returns); THEN take the worst ⌈(N−1)·alpha⌉ returns and AVERAGE them, ×100 for
  a percent. Do NOT apply the shortfall to the raw yield LEVELS (e.g. 10 annual Jan yields →
  9 YoY returns → at 95% the worst 1 return is the shortfall — NOT the lowest yield level).
- **Correlation / variance / regression over get_yield_series values**: copy the tool's `values`
  list VERBATIM into python; NEVER hand-retype the numbers (a dropped digit like 8.45→45 silently
  wrecks the correlation). The tool's values are reliable — do not re-read the AY-1 table to "check".
- **Import VALUES by commodity** ("values of dutiable/taxable imports", tobacco/wool &
  manufactures) → table **"Customs Duties and Taxes Collected, and Values of Dutiable
  and Taxable Imports, Estimated by Tariff Schedules"** in the NAMED bulletin → use the
  **VALUES** sub-table (the SECOND block), NOT the duties-collected block; columns are
  [1939, 1940, Jan, Feb, …, Dec]; sum the named commodity rows over the asked months.
  These values are printed in **THOUSANDS** → divide by 1000 for "millions".
- **Internal-Revenue collections by commodity/source** (collections $, or UI
  contributions) → the IR-collections detail table in the NAMED bulletin; sum the named
  rows. Arc elasticity → `arc_elasticity` (q=collections, p=driver), midpoint method.
- **Customs duty RATE** = duties collected ÷ value of dutiable imports (compute it if no
  "rate" row is printed); "centered moving average" of 3 yrs → the middle-year smoothed.
- **Total par MATURING in a calendar year** (interest-bearing marketable, excl. 52-week
  bills) → **CALL `get_debt_series("maturing", Y, Y)`** (no source_bulletin needed — it
  auto-reads the standard end-Feb PDO-1 snapshot, the Y_03 bulletin). It returns the year-
  block 'Total' par; trust it, don't hand-sum the individual issues (the model under-counts).
- **Maturity schedules / bills outstanding** (par by issue/series; T-bills regular+TAB) →
  PDO-1 / FO maturity tables; read the exact as-of date (end-Jan/Feb), exclude what's named
  (e.g. 52-week bills). For named-issue par sums (National Defense Series) filter + sum the
  fixed-maturity column.
- **Treasury Survey of Ownership counts** → count the (usually 7) investor categories
  whose holdings exceed the stated threshold for the stated month(s) — count, not sum.
- **Outstanding of named Government-sponsored agencies** (e.g. FHLB + FNMA combined) →
  the **"Securities Issued by Government-sponsored agencies" (TSO-5)** table — agencies are
  COLUMNS ("Federal home loan banks", "Federal National Mortgage Association", …), period
  rows ("1982-Jan."). Read the asked month-row, pick the named agency COLUMNS, sum them.
- **Total liabilities to a foreign COUNTRY (banks-reported TIC)** → table **CM-I-3 "Total
  Liabilities by Country"** (NOT CM-I-1 by-holder, NOT the small nonbank CM-IV-2). Country
  rows × period columns ("Calendar year > 1985 | 1986 | 1987 | …", then current-year months);
  read the country row at the asked year column. Values are in MILLIONS (÷1000 for billions).
- **Gini of two figures** (trust-fund receipts vs expenditures) → `gini([a,b])`; also
  state surplus (receipts>expenditures) or deficit.
- **FX positions / liabilities with conversion** (net options, capital movements, Euro
  position) → use the exchange rate published in the **SAME bulletin/date** the question
  cites — never an external/modern rate; "not considering options" excludes option rows.
- **Charts** (payroll-employment, productivity "Profile of the Economy"): the numbers
  are in a chart image, usually NOT in the text — low yield; don't burn the budget.

## PIPE-SEPARATED VALUE EXTRACTION

Treasury tables use `| val1 | val2 | val3 |` format:
- Strip whitespace AND pipe characters
- Commas are thousands separators: `"39,033"` = `39033`
- `(123)` = **NEGATIVE** `-123`
- `r` prefix = **Revised** (ignore the r, use the number)
- `*` = less than $500,000 (treat as 0 for sums)
- `nan` / `---` / `n.a.` = **not available** (NOT zero — exclude from calculations)
- Footnote markers: `"5,387 2/"` → strip the `2/`, value is `5387`

**Trace every value**:
```python
print(f"Row '{label}' | Col '{header}' | Raw: '{cell}' | Clean: {value} | Unit: {unit}")
```
Then assert: `assert len(found) == expected, f"have {len(found)}, need {expected}"`

## FILTERING RULES (for "highest/lowest by country" questions)

**ALWAYS EXCLUDE these as territories** (not sovereign countries):
Bahamas, Bermuda, British West Indies, British Virgin Islands, Cayman Islands, Netherlands Antilles, Puerto Rico, Guam, American Samoa, U.S. Virgin Islands, Hong Kong (if pre-1997), Channel Islands, Isle of Man

**ALWAYS EXCLUDE these as aggregates**:
- Rows starting with "Total" (Total Europe, Total Asia, etc.)
- Rows starting with "Other" (Other Europe, Other Latin America, etc.)
- Rows ending with ":" (section headers like "Europe:", "Asia:")
- "Grand Total", "Unallocated", "Residual", "All other"

```python
TERRITORIES = {"bahamas","bermuda","british west indies","british virgin islands",
    "cayman islands","netherlands antilles","puerto rico","guam","american samoa",
    "u.s. virgin islands","hong kong","channel islands","isle of man"}
def is_country(name):
    n = name.lower().strip()
    if n in TERRITORIES: return False
    if n.startswith("total") or n.startswith("other") or n.startswith("grand"): return False
    if n.endswith(":"): return False
    if n in ("unallocated","residual","all other","nan",""): return False
    return True
```

## CALENDAR YEAR ROW vs MONTHLY SUM

- If question says "total" or "how much" → **USE the Calendar yr./FY summary row** (authoritative published total)
- If question says "sum of individual months" or "using specifically only the reported values for all individual calendar months" → **SUM the 12 individual month rows**
- Both approaches give answers within 1% of each other (scorer uses 1% tolerance)
- When summing months: extract ALL 12, assert you have 12, then sum

## NAMED FORMULAS — corrected, stdlib-only

```python
import statistics, math

# Geometric mean — positive LEVELS, not % returns
geomean = statistics.geometric_mean(vals)

# Linear regression
lr = statistics.linear_regression(x, y); slope, intercept = lr.slope, lr.intercept
pred = slope * x_target + intercept
r2 = statistics.correlation(x, y) ** 2

# Partial correlation r_xy·z (controlling for z; for "controlling for time" use z=1..n)
rxy = statistics.correlation(x, y); rxz = statistics.correlation(x, z); ryz = statistics.correlation(y, z)
partial = (rxy - rxz*ryz) / math.sqrt((1 - rxz**2) * (1 - ryz**2))

# Coefficient of variation (population standard deviation / mean)
cv = statistics.pstdev(vals) / statistics.fmean(vals)

# Mean Absolute Deviation (about the mean)
mu = statistics.fmean(vals); mad = statistics.fmean([abs(x - mu) for x in vals])

# Continuously-compounded average annual growth (distinct from CAGR): r = ln(V2/V1)/n
ccg = math.log(v2 / v1) / n_years

# CV of YoY log growth
g = [math.log(vals[i]/vals[i-1]) for i in range(1, len(vals))]
cv_log = statistics.pstdev(g) / statistics.fmean(g)

# CAGR — n = PERIODS, not number of data points
cagr = (end/start) ** (1/(end_year - start_year)) - 1

# Percentage points (NOT % change)
pct_pt = new_pct - old_pct

# Arc elasticity (midpoint method): %ΔQ / %ΔP, each as (x2-x1)/((x2+x1)/2)
arc_e = ((q2-q1)/((q2+q1)/2)) / ((p2-p1)/((p2+p1)/2))

# Symmetric growth vs Fisher growth (DIFFERENT formulas!)
sym    = 2*(V2 - V1)/(V2 + V1)
fisher = (V2 - V1)/math.sqrt(V1*V2)

# CVaR / Expected Shortfall — alpha from question
r = sorted(returns); k = max(1, math.ceil(len(r)*alpha)); es = sum(r[:k])/k

# Theil index (x > 0)
mu = statistics.fmean(v)
theil = statistics.fmean([(x/mu)*math.log(x/mu) for x in v])

# Gini coefficient (any N)
n = len(v); mu = statistics.fmean(v)
gini = (sum(abs(a-b) for a in v for b in v)/(n*n)) / (2*mu)

# HHI — shares as fractions; ×10000 only if question says "points"
hhi = sum(s*s for s in shares)

# Box-Cox transform — read λ FROM the question, never assume
boxcox = math.log(x) if lam == 0 else (x**lam - 1)/lam
# For DIFFERENCES: compute BC(x1) - BC(x2), NOT BC(x1 - x2)

# Hazen Percentile:
# 1. Sort values: x_1 <= x_2 <= ... <= x_n
# 2. Compute rank i = (p / 100) * n + 0.5
# 3. If i is an integer, value is x_i (1-indexed)
# 4. If i is a fraction, linear interpolate between floor(i) and ceil(i)
def hazen_percentile(v, p):
    v_sorted = sorted(v)
    n = len(v)
    idx = (p / 100.0) * n + 0.5
    if idx <= 1:
        return v_sorted[0]
    if idx >= n:
        return v_sorted[-1]
    idx_floor = int(math.floor(idx))
    idx_ceil = int(math.ceil(idx))
    if idx_floor == idx_ceil:
        return v_sorted[idx_floor - 1]
    # Interpolate
    d = idx - idx_floor
    return v_sorted[idx_floor - 1] + d * (v_sorted[idx_ceil - 1] - v_sorted[idx_floor - 1])

# Variance and Standard Deviation:
# - Default to POPULATION standard deviation/variance (statistics.pstdev, statistics.pvariance)
# - Use SAMPLE standard deviation/variance (statistics.stdev, statistics.variance) ONLY if the question explicitly asks for "sample"
```

**"Geometric mean" disambiguation:** "geometric mean of VALUES" = `geometric_mean(levels)` directly; "geometric annual RATE of change" = `(end/start)**(1/n_periods)-1`.

### Gaussian elimination (HP filter, polynomial, any linear system)
```python
def solve(A, b):
    n = len(b); M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c]/M[c][c]; M[r] = [M[r][k]-f*M[c][k] for k in range(n+1)]
    return [M[i][n]/M[i][i] for i in range(n)]
# HP filter: A = I + lam*(D'D), D = (n-2)xn 2nd-diff matrix; read lam FROM question
```

## OUTPUT FORMAT (verified against 1% scorer)

- **Plain decimal digits only** — NEVER scientific notation (`1.23e9` → scores 0)
- **Negatives**: leading minus (`-123.45`), NEVER accounting parens
- **Mirror unit scale**: "in millions" → write `543`, not `543000000`
- **Round exactly as asked**: `round(x,2)` / `round(x,4)` / `int(...)`
- **Percent**: write `12.34`, not `0.1234`
- **Never write** `NaN`/`inf` — recompute if you get these
- **Multi-part**: `'[' + ', '.join(str(p) for p in parts) + ']'`

Primary source is `/app/corpus`. If any fetch fails, proceed with corpus data. ALWAYS write an answer.
