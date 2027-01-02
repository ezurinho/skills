---
name: ad-privileged-groups
description: Review Active Directory privileged identities and delegation through read-only directory evidence.
---

# Review AD Privileged Groups

## When to use

Use for an authorized review of administrative access in an Active Directory forest. Include built-in privileged groups, nested groups, delegated organizational-unit rights, service identities, and emergency accounts; do not assume that a group name alone describes effective access.

## Low-impact workflow

1. Obtain a read-only directory export and the owner's approved access model. Record the forest, domain, collection time, and source of each group and access-control entry.
2. Resolve nested memberships for privileged groups and delegated roles. Map each effective principal to an owner, purpose, approval, last review, and account lifecycle status.
3. Check whether service and emergency accounts have documented restrictions and monitoring. For a small owner-approved sample, reconcile directory rights with the actual administrative workflow; do not sign in as another user.
4. Ask the owner to confirm exceptions and compensating controls before classifying an entitlement as excessive.

## Confirmation and false positives

Confirm a finding when a principal has effective administrative rights outside the approved access model and the owner cannot show a valid need or control. Direct group membership is not the entire authorization picture: nested groups, delegated ACLs, cross-forest trusts, and temporary access systems can change the result. An old logon timestamp alone does not prove an account is unused.

## Report and stop

Report the principal using a redacted identifier, effective right, path by which it is granted, owner decision, and least-privilege remediation. Do not add or remove members, reset credentials, request tickets, or attempt privilege escalation. Stop when the access path is demonstrated or the review exceeds the approved directory scope.

## References

- [Microsoft: Active Directory security groups](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups)
- [Microsoft: securing privileged access](https://learn.microsoft.com/en-us/security/privileged-access-workstations/privileged-access-strategy)
