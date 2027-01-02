---
name: ad-ldap-channel-protection
description: Check Active Directory LDAP signing and channel binding through policy and audit evidence.
---

# Review AD LDAP Channel Protection

## When to use

Use when authorized to assess domain-controller LDAP protection and client compatibility. Signing, TLS, and channel binding address different transport and authentication cases; review each separately.

## Low-impact workflow

1. Inventory in-scope domain controllers, LDAP endpoints, and client groups from the directory owner's records. Identify where LDAP and LDAPS are actually used.
2. Read effective domain-controller and client policies for LDAP signing and channel binding, including policy precedence and staged exceptions. Inspect certificate deployment for LDAPS.
3. Review relevant directory-service audit events for unsigned binds and channel-binding failures over a representative owner-approved period. Correlate each event with an application owner before proposing enforcement changes.
4. Compare the observed settings and client behavior with the organization's approved baseline and Microsoft's current deployment guidance.

## Confirmation and false positives

Confirm a gap when an in-scope LDAP path permits the prohibited bind or lacks the required channel protection under the approved baseline. A registry value alone may not reflect effective policy; an event may come from a legacy client already being remediated. A protected TLS path and a non-TLS SASL path must not be treated as equivalent.

## Report and stop

Report the controller, effective policy, affected client class, event evidence, and compatibility owner. Do not run NTLM or LDAP relay, perform bind guessing, or change enforcement settings during the check. Stop at configuration and log evidence; coordinate any live compatibility test with the owner.

## References

- [Microsoft: LDAP signing and channel binding](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/ldap-signing)
