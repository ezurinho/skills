---
name: free-deploy
description: Use when a user wants to publish, host, preview, or deploy a website or application at zero or minimal cost. Covers static sites and full-stack applications separately, selects a suitable provider, performs deployment when authorised, and verifies the live result.
---

# Free Deploy

## Mission

Get the project online using the lowest practical total cost and the least operational friction, without hiding limitations or creating surprise bills.

A successful outcome is a working, verified deployment and a clear explanation of ongoing costs—not simply a list of hosting providers.

## Non-negotiable rules

- Verify current pricing, quotas, restrictions, and product status from official provider pages before recommending a platform. Free tiers change frequently.
- Never claim a service is free without checking what is included and what triggers charges.
- Do not create paid resources, enable billing, or accept a paid plan without explicit user approval.
- Do not expose secrets, API keys, private repositories, environment variables, or personal data.
- Do not make a public repository when the source should remain private.
- Preserve the user's existing hosting and deployment setup unless a change is justified.
- Never claim deployment succeeded until the live URL has been checked.

## Workflow

### 1. Inspect the project

Determine:
- Static site or full-stack application.
- Framework, build tool, runtime, and package manager.
- Build command and output directory.
- Required environment variables and secrets.
- Backend, database, storage, authentication, scheduled jobs, and other services.
- Current Git repository and deployment configuration.
- Domain requirements.
- Expected traffic, file sizes, and bandwidth.
- Whether the project or its data must remain private.

Inspect configuration and build locally where possible. Do not assume a project is static just because it has a frontend.

### 2. Choose the deployment path

Keep the two deployment paths distinct.

## Path A: Static websites

Suitable for HTML, CSS, JavaScript, static exports, documentation, portfolios, and frontend builds that do not require a server at runtime.

Candidate providers to evaluate:
- GitHub Pages: https://pages.github.com/
- Cloudflare Pages: https://pages.cloudflare.com/
- Netlify: https://www.netlify.com/pricing/
- Vercel: https://vercel.com/pricing
- Render Static Sites: https://render.com/pricing

Compare:
- Supported build systems and output directories.
- Git-based deployment and preview deployments.
- Bandwidth, build-minute, request, and storage limits.
- Custom domain and TLS support.
- Server-side functions or edge-function limits if needed.
- Private repository support and account requirements.
- Commercial-use restrictions, fair-use terms, and overage behaviour.
- Whether the free plan can suspend, throttle, or restrict the site.

Do not assume the providers have identical capabilities. Choose the simplest provider that fits the project and current terms.

## Path B: Full-stack applications

A full-stack app may need separate hosting for frontend, API/backend, database, object storage, authentication, queues, and scheduled work.

Candidate providers to evaluate by component:
- Cloudflare Workers / Pages: https://developers.cloudflare.com/
- Vercel: https://vercel.com/pricing
- Netlify: https://www.netlify.com/pricing/
- Render: https://render.com/pricing
- Fly.io: https://fly.io/docs/about/pricing/
- Railway: https://railway.com/pricing
- Supabase: https://supabase.com/pricing
- Neon: https://neon.com/pricing
- Firebase: https://firebase.google.com/pricing
- Turso: https://turso.tech/pricing

These are candidates, not guarantees of a currently free production tier. Verify each service's live pricing, eligibility, sleep/suspension behaviour, included usage, overages, and region availability.

Evaluate the whole architecture, not just the frontend host. A free frontend plus a paid database is not a free deployment.

Consider:
- Whether the app can be simplified to static hosting.
- Whether a serverless or edge runtime fits the workload.
- Whether a managed database's free tier is sufficient.
- Cold starts, sleeping services, connection limits, storage limits, backups, and data egress.
- Secrets management and private networking.
- Vendor lock-in and data portability.
- What happens when a quota is exceeded.

### 3. Estimate total cost and risk

Create a concise cost view:

| Component | Provider/plan | Current included allowance | Likely cost or risk |
|---|---|---|---|
| Frontend | Selected host | Verify official terms | Overage, build limits |
| Backend | Selected runtime | Verify official terms | Compute, sleep, requests |
| Database | Selected service | Verify official terms | Storage, compute, connections |
| Storage | Selected service | Verify official terms | Capacity, egress |
| Domain | Registrar | Usually separate | Annual renewal |

Include domain registration, email, storage, API usage, bandwidth, and any other necessary paid component. A custom domain is often an additional cost even when hosting is free.

If usage is unknown, explain the assumptions and identify the quota most likely to be reached.

### 4. Select the simplest viable option

Prefer:
1. Existing provider if it meets the need and costs less to keep.
2. A free plan that genuinely supports the workload.
3. A low-cost plan with predictable pricing if free options are unreliable.
4. A simpler architecture if it removes unnecessary paid services.

Do not optimise for a nominal $0 price if the service is unsuitable, unreliable, or likely to create a surprise bill.

Present the chosen provider and a concise reason. If deployment would create cost or change repository visibility, obtain approval before that step.

### 5. Prepare the project

- Confirm the app builds locally.
- Identify the correct build and start commands.
- Set the correct output directory.
- Configure runtime versions.
- Configure environment variables securely through the provider's dashboard or secret store.
- Ensure secrets are not committed.
- Add redirects, rewrites, headers, or SPA fallback rules only when needed.
- Configure database migrations and seed data carefully.
- Confirm health checks and production start behaviour.
- Review repository visibility before connecting it.

### 6. Deploy

Use the provider's supported workflow, such as Git integration, CLI, or dashboard.

Before any action that creates billing, changes visibility, deletes resources, or affects production data, obtain user approval.

Use the user's existing authenticated session or authorised tooling where available. Do not ask them to paste credentials into chat. If account authentication is unavailable, provide exact steps for the user to complete and continue with any non-authenticated preparation possible.

### 7. Verify the live deployment

Check:
- The deployment reports success.
- The public URL resolves over HTTPS.
- The expected page or application loads.
- Key routes work, including direct navigation and refresh.
- Static assets load.
- Forms and core interactions work where testable.
- API calls and database connectivity work where applicable.
- No secrets or debug output are exposed.
- Browser and server logs show no obvious critical errors.
- The deployed version matches the intended commit or build.

For a full-stack app, test at least one complete critical user journey. Do not use real customer data for tests without permission.

### 8. Hand off clearly

Report:
- Live URL.
- Provider and plan.
- What was deployed.
- Verification performed and its result.
- Current known limitations.
- Free-tier quotas and possible cost triggers.
- How future deployments happen.
- How to roll back or remove the deployment, when known.

If deployment could not be completed, say precisely what blocked it and provide the next actionable step. Do not describe a prepared configuration as a live deployment.

## Decision checklist

Before finalising, confirm:
- [ ] Static or full-stack architecture correctly identified.
- [ ] Current official pricing and limits checked.
- [ ] Total required services considered.
- [ ] No paid resource created without approval.
- [ ] Secrets protected.
- [ ] Repository visibility respected.
- [ ] Build and deployment completed.
- [ ] Live URL checked.
- [ ] Costs, limits, and remaining work disclosed.
