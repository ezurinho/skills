---
name: upwork-scan
description: Scan your logged-in Upwork feed via Claude in Chrome and produce application-ready job cards. Use at the start of any application session, or on "scan". Requires the browser attached to the session, a logged-in Upwork session in Chrome, and a config.md next to this file (copy config.example.md on first run).
---

# Upwork scan

Goal: turn ~20 minutes of assisted feed-reading into a shortlist of application-ready cards, so the human's per-application cost collapses to recording their video or writing their proposal, and approving the submit. The assistant reads and drafts; the human decides and clicks.

Account-safety posture, non-negotiable: no scraping, no auto-apply, no bulk anything. This is the user's own logged-in feed, read in their own browser at human pace. Every outbound action (submit, message, boost) is approved by the human per action. If the marketplace ever asks for verification, that is the human's to complete.

## Configuration

Read `config.md` in this skill's folder before scanning. It defines: the query list, the hard gates (minimum rate, maximum proposals, freshness), the green flags, the tier definitions, the card format, and the scan cadence. If `config.md` does not exist, copy `config.example.md` to `config.md`, tell the user you did, and ask them to tune the gates before the first real scan; the example values are neutral defaults, not advice. Do not hard-code strategy in this file; when a run teaches a durable lesson, append it to the Learnings section at the bottom and adjust config defaults only with the user's agreement.

## Preconditions

1. Browser tools attached (`mcp__claude-in-chrome__*` via ToolSearch, one batched select call). `tabs_context_mcp` first.
2. The user logged into the marketplace in Chrome (check for the avatar, not a "Log in" button). If logged out, ask them to log in NOW and wait: logged-out feeds hide proposal counts and private listings, and the public feed skews to swarmed generic posts.
3. Work in a dedicated tab; if the user is recording or mid-flow in a tab, create a new one and never touch theirs.

## Sources

1. Best Matches (`/nx/find-work/best-matches`): tiles carry proposals, payment status, and client spend inline. Scroll several times before extracting; the list lazy-loads.
2. Saved searches if the user has them (most reliable), else URL queries: `/nx/search/jobs/?q=<term>&sort=recency`. Single-word terms only via URL; the SPA sometimes drops the query and shows an unfiltered feed, so ALWAYS verify the term is highlighted in results before trusting a page. Multi-word queries need the on-page search box or a saved search.
3. Prefer build-flavored terms over role-words: role-words ("virtual assistant", "data entry") return staffing posts, not build projects.

## Extraction primitive

Read the list view, not card-by-card clicks. One `javascript_tool` call per results page (selectors current as of 2026-08; adjust when the DOM shifts):

```js
const all=[...document.querySelectorAll('article, section')].filter(s=>s.querySelector('a[href*="/jobs/"]'));
const tiles=all.filter(t=>!all.some(o=>o!==t&&t.contains(o))); // innermost only: a wrapper section would smear the whole page into one tile
const seen=new Set();
tiles.map(a=>{const l=a.querySelector('a[href*="/jobs/"]');let id='';try{id=(new URL(l.href).pathname.match(/~0\d+/)||[''])[0];}catch(e){}
if(!id||seen.has(id))return null; seen.add(id); const t=a.textContent.replace(/\s+/g,' ');
const prop=(t.match(/Proposals: ?(50\+|\d+ to \d+|Less than \d+)/)||['?'])[0];
const ver=t.includes('Payment verified')?'PV':(t.includes('Payment unverified')?'UNV':'?');
const spent=(t.match(/\$[\d,.]+[KM]?\+? spent/)||[''])[0];
const rate=(t.match(/Hourly: \$[\d.]+\s*-\s*\$[\d.]+|Est\. budget: \$[\d,.]+|Fixed-price/)||[''])[0];
return [id,prop,ver,spent,rate,l.textContent.trim().slice(0,60)].join(' | ');}).filter(Boolean).join('\n')
```

Gotchas that cost us real debugging time: keep FULL job ids (~21 digits; truncated ids 404). Never emit `location.search` or raw hrefs with query strings (the extension's data guard blocks the call). Pace navigations with 4-8 second waits; rapid-fire loads hit bot walls. If a page shows the wrong results, renavigate via a different page and retry once. If extraction returns zero tiles on a page that visibly has jobs, the DOM has shifted: say so plainly, fall back to `read_page`/screenshots for this run, and update the selectors afterward; do not loop the same call.

## The funnel

Apply the config's hard gates silently, then rank survivors by its green flags. Two useful physics facts about this market: generic-keyword posts hit 50+ proposals within an hour, while specific technical posts sit at 5-15, so specificity is where the winnable windows live, and windows age in hours, so scan frequency beats scan depth. Tier survivors per the config (typically a FIT tier for direct matches and a REP tier for good-client experience-builders).

## Deep-read and card

Deep-read survivors only: `/jobs/~<fullid>/`, scroll, `get_page_text` (activity and client data render when logged in). Produce one card per survivor in the config's card format. A strong default: the job facts (budget, level, age, proposals, client history), one why-us sentence, a drafted opening line short enough to survive the applicant-card preview (clients see only the first couple hundred characters of a cover letter before the fold; verify the current cutoff in your own market), plus whatever pitch-plan fields your config defines.

## Close the run

Append a run-log row (queries, scanned, deep-read, carded) wherever the user tracks it. Report cards by tier with the time-sensitive ones flagged. If a user-side 30-second blocker surfaces (login, verification), ask immediately; never defer it to a future session. New durable lessons go under Learnings below.

## Learnings

(Accrues per run. The gotchas and market notes in the sections above are the seed lessons, from the first three real runs of this skill.)
