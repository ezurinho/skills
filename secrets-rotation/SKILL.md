---
name: secrets-rotation
description: Automate scheduled secret rotation, secret scanning, break-glass access, and dual-control revocation
---

# Secrets Rotation and Management

## When to Use
- Standing up secret storage for a new service (database passwords, API keys, signing keys)
- After a suspected leak or a compromised team-member laptop
- Preparing for SoC 2 / ISO 27001 where rotation evidence is required
- Migrating from environment variables in CI to a proper vault
- Replacing long-lived cloud credentials with short-lived workload identity
- Incident response: urgent rotation of every credential in a blast radius

## When NOT to Use
- For credentials a human enters at login — rotation policies for these are covered under authentication
- For ephemeral tokens that already expire quickly (OIDC federation, STS) — rotation is implicit
- When there is no secret store — build that first, rotation comes after

## Core Principles
1. **Short-lived beats rotated:** a 15-minute STS token is safer than a monthly-rotated static key. Prefer workload identity (OIDC, IAM roles, SPIFFE) before manual rotation.
2. **Rotation must be automatic:** any process that depends on a human to rotate on time will fail. Calendar reminders are not a control.
3. **Two active versions during rotation:** overlap old and new so consumers can roll over without an outage. Revoke the old only after all consumers have moved.
4. **Break-glass is observable:** emergency access paths must exist, must be rare, and must be logged and reviewed.
5. **Secrets belong in a vault, not in env files:** HashiCorp Vault, AWS/GCP/Azure Secret Manager, 1Password Secrets Automation. Env vars are the output, not the store.
6. **Scan continuously:** committed secrets happen. Pre-commit hooks catch most, CI secret scanning catches the rest, and rotating on detection is mandatory.
7. **Least blast radius:** scope each credential to one workload, one region, one action. Revoking is cheap when scope is small.

## Step-by-Step Execution
1. **Inventory secrets.** Every DB password, API key, signing key, webhook secret, TLS cert, SSH key, and OAuth client secret. Record owner, consumer(s), and sensitivity.
2. **Centralise storage.** Move everything into a vault. Remove copies from `.env` files, CI variables, Slack, Notion. The vault is the source of truth.
3. **Classify by rotation strategy.** Three buckets: (a) replace with short-lived tokens, (b) auto-rotated by the vault, (c) manually rotated with a runbook.
4. **Enable workload identity where possible.** GitHub Actions OIDC -> AWS/GCP/Azure. Kubernetes service accounts -> workload identity. Eliminates static cloud keys entirely.
5. **Automate remaining rotations.** Vault dynamic secrets for DB credentials, scheduled rotation Lambdas for static keys, webhook secret rotation handlers in your app.
6. **Implement dual-version support.** The app accepts either the old or the new secret during the overlap window. Rotate in phases: issue new -> roll consumers -> revoke old.
7. **Add secret scanning.** `gitleaks`, `trufflehog`, or GitHub Secret Scanning. Pre-commit hook + CI job + historical scan of the full history.
8. **Write runbooks.** For every secret type, how to rotate, how to revoke, and what to do if it leaks.
9. **Define break-glass.** A separate vault, separate auth, MFA-required, accessed only by incident commanders. Every use triggers an alert and review.
10. **Drill quarterly.** Rotate a production secret end-to-end as a planned exercise. Time it. Identify any step that still needed a human.

## Key Patterns / Examples

### Rotation SLAs
| Secret type | Max age | Rotation trigger |
|---|---|---|
| Database password (vault dynamic) | 1-24 hours | automatic on lease |
| Application signing key (JWT, cookies) | 30-90 days | scheduled + incident |
| API key to third-party | 90 days | scheduled + vendor notice |
| TLS certificate | 90 days (Let's Encrypt) | automated renewal |
| SSH host keys | 1 year | scheduled |
| OAuth client secrets | 1 year | scheduled + staff offboarding |
| Root/break-glass | Never, but revoke on use | alarm-driven |

### Dual-version rotation (JWT signing key)
```typescript
// src/auth/keys.ts
export interface KeySet {
  readonly current: { kid: string; key: KeyObject };
  readonly previous?: { kid: string; key: KeyObject };
}

export function verify(token: string, keys: KeySet): Claims {
  const { kid } = decodeHeader(token);
  const match = [keys.current, keys.previous].find(k => k?.kid === kid);
  if (!match) throw new InvalidTokenError("unknown kid");
  return verifyJwt(token, match.key);
}

// Rotation procedure:
// 1. Fetch new key from vault, set as `current`, demote old to `previous`.
// 2. Publish both `kid`s in JWKS.
// 3. Wait 2x max token lifetime.
// 4. Drop `previous` from JWKS and config.
```

### GitHub Actions OIDC to AWS (no static keys)
```yaml
permissions:
  id-token: write
  contents: read

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: arn:aws:iam::123456789012:role/deploy
          aws-region: eu-west-2
      # no AWS_ACCESS_KEY_ID in repo secrets at all
```

### Secret scanning (pre-commit + CI)
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.18.4
    hooks:
      - id: gitleaks
```

## Anti-Patterns

**Bad:** rotating by editing `.env` on each server and restarting.
```
ssh prod-1 'sed -i s/OLD/NEW/ /etc/app.env && systemctl restart app'
# no audit, no rollback, no dual version, no consumers coordinated
```
**Good:** vault-backed config, app reads at startup and on SIGHUP, rollout via deploy.

**Bad:** adding a Slack reminder to rotate a production DB password annually.

**Good:** dynamic DB credentials issued per-workload with 24-hour leases.

**Bad:** sharing a single "admin" API key across engineers via 1Password.

**Good:** per-engineer keys or SSO-backed access with short-lived tokens and attributable audit logs.

## Checklist
- [ ] All secrets live in a vault; no production secrets in env files or CI variables
- [ ] Workload identity (OIDC/IAM) used for cloud access instead of static keys
- [ ] Rotation is automated for every rotatable secret
- [ ] Apps support dual-version overlap during rotation
- [ ] Pre-commit and CI secret scanning enabled, including history scan
- [ ] Runbooks exist per secret type for planned and emergency rotation
- [ ] Break-glass path defined with alerting and post-use review
- [ ] Rotation metrics: time since last rotation, % overdue, quarterly drill success
- [ ] Logs retain rotation and access events per retention policy
- [ ] Incident response includes "rotate all secrets in blast radius" step
- [ ] Staff offboarding triggers automatic revocation of personal credentials
- [ ] TLS certs auto-renew with monitoring for expiry < 30 days

## Common Pitfalls
- **Hard-coded consumers:** an app that reads the secret once at boot and never again. Mitigation: re-read on SIGHUP or short cache TTL.
- **Rotation without coordination:** one consumer updated, the rest break. Mitigation: orchestrated rollout and dual-version support.
- **Secret in logs:** one `console.log(config)` exfiltrates everything. Mitigation: redaction in logger, dedicated secret type that stringifies to `[REDACTED]`.
- **Unbounded access:** everyone can read every secret in the vault. Mitigation: RBAC per path or namespace.
- **Untouched legacy keys:** old integrations still use credentials no one knows about. Mitigation: vault access audit + revoke unused after 30 days.
- **Break-glass creep:** "temporary" elevated access becomes permanent. Mitigation: time-bound grants, automatic revocation, review log.

## Further Reading
- NIST SP 800-57 Part 1 — cryptographic key management recommendations, including rotation periods
- HashiCorp Vault Dynamic Secrets documentation — pattern for short-lived DB credentials
- CIS Benchmarks for cloud providers — concrete rotation expectations for IAM, KMS
- OWASP Secrets Management Cheat Sheet — practical checklist for app-level secrets
- "Zero Touch Production" (Google SRE book) — patterns for eliminating long-lived credentials
