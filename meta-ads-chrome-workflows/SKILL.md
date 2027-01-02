---
name: meta-ads-chrome-workflows
description: Use this skill whenever the user wants to operate, audit, edit, or troubleshoot Meta Ads Manager (Facebook/Instagram ads, business.facebook.com, adsmanager.facebook.com) using a browser automation extension. This includes campaign audits, ad set edits (audience, age, placements, budgets), ad creation/edits, publishing drafts, troubleshooting delivery, and pixel/conversion diagnostics. Trigger this skill even if the user doesn't say "Claude in Chrome" — if they're asking for help operating their ads account in any browser-automation context, this skill applies. Meta's UI has unique behaviors (tab-spawning, draft queue bundling, recommendation popups, permission-resetting URLs) that will derail a session if not handled correctly. Use this skill before starting any Meta Ads work, not after problems appear.
---

# Claude in Chrome — Meta Ads Manager Workflows

Meta Ads Manager is a high-stakes browser automation target: real money, real campaigns, and a UI that fights extension automation in subtle ways. This skill documents the patterns, traps, and workflows that consistently cause Claude in Chrome (CC) sessions to fail — and how to handle them.

If you're about to operate Meta Ads Manager via CC, read this first. Skipping this read costs the user time and potentially money.

## Core principle: Meta is real money

Every click in Meta Ads Manager can cost real money or affect live spending. The default mode for any session is **read-only investigation first, edits second, publishes last**. When in doubt, stop and ask the user. Never assume an action is safe because it "looks like" a budget reduction or a save-to-draft — verify the actual UI state before clicking.

## The five gotchas that derail sessions

These are not theoretical. Each one has wrecked real sessions. Internalize all five before starting.

### 1. Tab spawning + chat tab binding

When a user clicks a campaign or ad set in Meta Ads Manager, Meta opens it **in a new tab**. CC's chat is bound to whichever tab it was opened in. So when CC tries to interact with the new tab, it either fails silently or operates on the wrong tab.

**The workaround the user discovered:**
1. Click the target (campaign / ad set / ad) — it opens in a new tab
2. Close the **original** Campaigns tab
3. **In the new tab**, open the Claude sidepanel chat fresh
4. CC now operates correctly in the right tab

When the user starts a Meta session, surface this pattern up front. Don't wait for the failure mode.

### 2. The "Your approved sites" persistence trap

CC's permissions to operate on a domain are configured in chrome-extension settings under "Your approved sites." If `adsmanager.facebook.com` and/or `business.facebook.com` are NOT in that list, CC will hit `permission_required: adsmanager.facebook.com` errors on every navigation, even if the user clicks "Approve" on individual prompts.

**The fix:** the user must add the domain to the persistent approved list (Claude in Chrome settings → Permissions → Your approved sites). Per-click approval is a band-aid that wears off on the next URL change.

If you see repeated `permission_required` errors, **stop**. Don't keep retrying. Tell the user the domain isn't on the approved-sites list and they need to add it.

### 3. The "Review and publish" draft queue bundles everything

Meta's Ads Manager queues draft changes account-wide and presents a single "Review and publish (N)" button at the top right. The N is **all pending changes across every campaign** — not just the ones from the current session.

This means: if a user has been editing campaigns over the last week and has 17 unpublished drafts when CC adds 4 more, hitting "Review and publish" publishes all 21 changes at once — including drafts the user may have forgotten about, may have abandoned mid-edit, or may have intentionally left as drafts.

**Always before publishing:**
- Read the queue counter and report it
- Click into "Review draft items" to enumerate what's queued
- Distinguish between "drafts CC made this session" and "pre-existing drafts the user may not remember"
- Get the user's explicit go-ahead before clicking publish, with full awareness of what else will go live

If the user says "publish it," echo back what the publish will include before clicking. This is non-negotiable on a real-money account.

### 4. The "Edit budget" recommendation popup hijack

When CC clicks the daily budget value on a campaign row, Meta often opens a **recommendation popup** that pre-fills a Meta-suggested budget (usually inflated). The popup's only buttons are "Publish" and "Save to draft." There's no clean "edit budget" mode here.

If CC just types the desired value over Meta's suggestion and clicks "Save to draft," the change may be processed by Meta's algorithm as "user rejected the recommendation," which can affect campaign signals.

**Always use the Edit pencil instead.** From the Campaigns list, click the pencil icon on the row (or select the row checkbox and click "Edit" in the toolbar). This opens a clean side editor without recommendation framing. If a recommendation popup appears anyway, dismiss it (Esc / X / click outside) and re-enter via the pencil.

### 5. The "Save to draft" learning-phase reset trap

Most edits to live ad sets — budget, audience, placements, schedule — can trigger Meta's "learning phase reset" warning. A learning reset throws out the campaign's trained delivery data and restarts optimization from scratch, often killing performance for a week or more.

Meta sometimes shows the warning explicitly ("Will restart learning phase"). Sometimes it shows the inverse ("Will not restart learning phase") which is the safe variant.

When you see a learning-phase warning that says it WILL restart, **stop and tell the user before saving**. The user may decide the change is worth the cost — but they need to make that choice consciously, not have CC commit them to it.

## Standard workflow patterns

### Pattern: Read-only audit (always start here)

Before any edits, run a read-only audit. This is read-only navigation only. No clicks on Edit, no clicks on toggles, no clicks on Publish or Discard.

For each ACTIVE (toggle ON) campaign, document:
- Daily budget and pacing
- Bid strategy and conversion event
- Pixel assignment and recent firing activity
- Audience: age range, geographic targeting (with explicit radius/cities/exclusions), custom audiences, lookalikes, detailed targeting interests, Advantage+ Audience toggles
- Estimated audience size
- Placements (Advantage+ vs manual)
- Ads under each ad set: format, headline summary, status (Active / In Review / Rejected / Learning), CTA, landing URL
- Performance flags: frequency (>3.5 = saturation), CPM (geographic context-dependent), Limited Delivery / Learning Limited / Out of Budget warnings

For each PAUSED (toggle OFF) campaign, document:
- When last active
- Last 30 active days performance
- Audience and creative still attached
- Any indicator of why it was paused
- Worth-reviving assessment from data alone

Cross-campaign:
- Audience overlap warnings between ad sets
- Pixel diagnostics (Events Manager) — events firing? errors?
- Age targeting summary across all active campaigns
- Geographic targeting summary across all active campaigns

### Pattern: Surgical edits (after audit)

Once the user has reviewed the audit and approved specific changes, batch them as drafts. Do NOT publish individually. Examples of common surgical edits:

- Remove a wrong geographic exclusion (e.g., "Boston (+25 mi)" excluding the actual target market)
- Revert age targeting to the correct range for the product (e.g., 25+ → 65+ for senior-focused services)
- Turn off Advantage+ Audience expansion (both Lookalike and Detailed Targeting expansion toggles) when audience parameters are being overridden
- Reduce daily budgets to match a budget cap

Per ad set, edit via the Edit pencil (never the inline cell click). Save as draft. Move to next. Final publish is bundled at the end after user review of the full draft queue.

### Pattern: Never pause campaigns

**Meta penalizes pauses by resetting the learning algorithm.** If the user wants to "stop" a campaign, the right move is usually to reduce its budget to a floor (e.g., $5/day) rather than pausing.

If the user explicitly asks to pause a campaign, confirm they understand the learning-reset cost before doing it. For client accounts, especially long-running ones, the cost of a pause can be weeks of recovery.

Some advanced users have weekend budget-dampening rules (e.g., dropping to $5/day on Saturdays and Sundays for businesses closed on weekends) — if the user mentions a budget management platform on top of Meta, respect its constraints.

### Pattern: Diagnosing "spend high, results zero"

When a campaign shows healthy spend and impressions but 0 conversions in the Results column, the failure mode is almost always one of these (in priority order):

1. **Pixel not firing the optimization event.** Check Events Manager → diagnostic panel. If the event hasn't fired in 7-14 days, the campaign has zero signal and is flying blind.
2. **Inverted geographic targeting.** Active ad set excludes the actual customer area (e.g., excludes "[city] (+25 mi)" where the target customers actually live).
3. **Wrong age range for the product.** Common when a Meta rep recommended dropping age to "force delivery" — fixed delivery, broke conversions because the audience doesn't match the product.
4. **Advantage+ Audience expansion overriding targeting.** Both Lookalike Expansion and Detailed Targeting Expansion ON means Meta can show the ad to anyone it thinks might convert, regardless of audience parameters.
5. **Audience too broad** (7M-200M+ size estimate). Meta can't learn from a broad audience on a small budget.
6. **Conversion event mismatched to campaign objective.** Lead Form campaigns optimizing for instant forms vs. Website Lead campaigns optimizing for pixel events — these are different signals.

Audit all six in order. The fix is usually one or two of them, not all six.

## What to do when permissions break

This will happen. The pattern:

1. CC reports `permission_required: adsmanager.facebook.com` or `Cannot access a chrome-extension:// URL of different extension`
2. Stop immediately. Do not try to type, click, or save while blind.
3. Ask the user to:
   - Click anywhere on the Meta tab to give it focus
   - Check Chrome's top-right for any extension popups blocking access (password managers, ad blockers, Claude's own re-auth modal)
   - Verify in Claude in Chrome settings → Permissions that `adsmanager.facebook.com` is in "Your approved sites"
   - If not, add it — per-click approvals don't persist across URL changes
4. If still broken: hard refresh the tab (Cmd+Shift+R / Ctrl+Shift+R). Drafts are server-side and survive refresh.
5. If still broken: close the parent Campaigns tab and open chat fresh in the editor tab (the tab-binding workaround from gotcha #1).

If all of that fails, fall back to instructing the user to make the edits manually with step-by-step Designer-style instructions. CC isn't the only path forward.

## Working style for Meta sessions

**Stop and ping the user when:**
- The "Review and publish" counter is non-zero before you start (means there are pre-existing drafts you need to identify before adding more)
- You see a learning-phase reset warning
- A recommendation popup appears
- An audience size estimate drops below 10,000 (might indicate too-narrow targeting)
- An audience size estimate stays above 1M after surgical fixes (might indicate Advantage+ wasn't actually turned off)
- Permissions break (don't retry blind — see permission section)
- Anything else looks unexpected

**Pacing:**
- A full account audit (5-10 campaigns) typically takes 30-60 CC steps
- Surgical edits to 3-5 ad sets typically take 30-50 CC steps
- Build in periodic check-ins between Parts of an audit so the user can act on early findings

**Verification habits:**
- Take a screenshot before any edit to confirm UI state
- Read the DOM to verify which element you're about to click
- After each edit, verify the new value is displayed and the draft queue counter incremented
- After all edits, take a final screenshot before any publish

## Final reminder

Meta Ads Manager will not be solved by brute force. Every minute spent reading this skill is paid back twice in avoided session failures. When the user says "audit my account" or "edit my ad sets," the best first step is often to surface the gotchas above explicitly so the user knows what to expect — then proceed with the audit. Transparency upfront beats damage control later.
