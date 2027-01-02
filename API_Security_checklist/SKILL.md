# API Security Checklist & Best Practices

> **Project:** API Security Hardening Guide
>
> **Purpose:** This document provides a comprehensive checklist for implementing a secure REST API. It is intended for AI code assistants and developers working with Laravel or any modern backend framework.

---

# Objectives

The API must ensure:

- Confidentiality
- Integrity
- Availability
- Authentication
- Authorization
- Non-repudiation
- Auditability

---

# 1. Strong Authentication

## Goal

Ensure only legitimate users can access protected resources.

## Requirements

- Use OAuth2 / JWT / Laravel Sanctum / Passport
- Enforce strong passwords
- Support Multi-Factor Authentication (MFA)
- Prevent credential stuffing
- Hash passwords using Argon2id or bcrypt
- Never store plaintext passwords

## Checklist

- [ ] Password hashing
- [ ] MFA supported
- [ ] Password complexity rules
- [ ] Password reset expiration
- [ ] Login attempt monitoring
- [ ] Secure password recovery

---

# 2. HTTPS Encryption

## Goal

Encrypt all communications.

## Requirements

- Force HTTPS
- Disable HTTP
- Enable HSTS
- Use TLS 1.2+
- Prefer TLS 1.3

## Checklist

- [ ] HTTPS enforced
- [ ] HSTS enabled
- [ ] TLS 1.3 preferred
- [ ] Redirect HTTP → HTTPS
- [ ] Secure cookies

---

# 3. Access Control

## Goal

Users may only access authorized resources.

## Requirements

- RBAC
- Policies
- Gates
- Resource ownership verification
- Admin permissions

## Checklist

- [ ] Authentication middleware
- [ ] Authorization middleware
- [ ] Resource ownership checks
- [ ] Admin-only routes
- [ ] Permission validation

---

# 4. Sanitize Input

## Goal

Prevent malicious input.

## Protect Against

- SQL Injection
- XSS
- Command Injection
- Path Traversal

## Requirements

- Trim strings
- Escape HTML
- Parameterized queries
- Never concatenate SQL

## Checklist

- [ ] Input sanitization
- [ ] ORM used
- [ ] HTML escaping
- [ ] Uploaded filenames sanitized

---

# 5. Secure Data Validation

## Goal

Validate every request.

## Requirements

- Server-side validation
- Type checking
- Length validation
- Allowed values
- File validation

## Checklist

- [ ] Required fields
- [ ] Max lengths
- [ ] File size validation
- [ ] MIME validation
- [ ] Enum validation

---

# 6. Rate Limiting

## Goal

Protect against abuse.

## Requirements

- Per-IP limits
- Per-user limits
- Endpoint-specific limits

## Example

```
Login:
5 requests / minute

API:
60 requests / minute

Password reset:
3 requests / hour
```

## Checklist

- [ ] Login throttle
- [ ] API throttle
- [ ] Registration throttle
- [ ] Password reset throttle

---

# 7. Throttle Login Attempts

## Goal

Prevent brute-force attacks.

## Requirements

- Increment failed attempts
- Temporary account lock
- CAPTCHA after repeated failures
- Log suspicious attempts

## Checklist

- [ ] Lock account
- [ ] Lock IP
- [ ] Cooldown period
- [ ] CAPTCHA

---

# 8. Token Expiration

## Goal

Limit stolen token lifetime.

## Requirements

- Short-lived access tokens
- Refresh tokens
- Token revocation
- Logout invalidates tokens

## Checklist

- [ ] Expiration time
- [ ] Refresh tokens
- [ ] Revocation endpoint
- [ ] Token blacklist (if applicable)

---

# 9. Secure Session Management

## Goal

Protect authenticated sessions.

## Requirements

- Rotate session IDs
- HttpOnly cookies
- Secure cookies
- SameSite cookies
- Automatic expiration

## Checklist

- [ ] HttpOnly
- [ ] Secure
- [ ] SameSite
- [ ] Session regeneration
- [ ] Logout destroys session

---

# 10. CSRF Protection

## Goal

Protect browser-based requests.

## Requirements

- CSRF tokens
- Validate every state-changing request
- SameSite cookies

## Checklist

- [ ] CSRF middleware
- [ ] CSRF tokens
- [ ] AJAX token support

---

# 11. Data Encryption

## Goal

Protect sensitive information.

## Encrypt

- Personal data
- Secrets
- API credentials
- Tokens
- Backup files

## Requirements

- AES-256
- Laravel Crypt
- Encrypted environment variables

## Checklist

- [ ] Database encryption
- [ ] Secret encryption
- [ ] Backup encryption

---

# 12. Secure Error Messages

## Goal

Do not expose internal information.

## Never expose

- Stack traces
- SQL queries
- File paths
- Framework versions
- Secrets

## Good Example

```json
{
  "message": "Unauthorized."
}
```

## Bad Example

```json
{
  "message":"SQLSTATE[23000]..."
}
```

## Checklist

- [ ] Generic errors
- [ ] Hidden stack traces
- [ ] Hidden SQL

---

# 13. Disable Default Error Pages

## Goal

Prevent information disclosure.

## Requirements

Disable:

- Laravel debug pages
- PHP errors
- Stack traces

## Checklist

- [ ] APP_DEBUG=false
- [ ] Production error pages
- [ ] Exception handler configured

---

# 14. Security Headers

## Goal

Protect browsers.

## Required Headers

```
Content-Security-Policy

X-Frame-Options

X-Content-Type-Options

Referrer-Policy

Permissions-Policy

Strict-Transport-Security

X-XSS-Protection
```

## Checklist

- [ ] CSP
- [ ] HSTS
- [ ] X-Frame-Options
- [ ] Referrer Policy

---

# 15. CORS Configuration

## Goal

Allow trusted origins only.

## Requirements

- Allow specific domains
- Restrict methods
- Restrict headers
- Restrict credentials

## Never

```
Access-Control-Allow-Origin: *
```

(for authenticated APIs)

## Checklist

- [ ] Allowed origins
- [ ] Allowed methods
- [ ] Allowed headers
- [ ] Credentials restricted

---

# 16. Logging & Auditing

## Goal

Maintain traceability.

## Log

- Login
- Logout
- Password changes
- Permission changes
- Token creation
- Failed authentication
- Suspicious activity

## Never Log

- Passwords
- Tokens
- Secrets
- Credit cards

## Checklist

- [ ] Authentication logs
- [ ] Audit logs
- [ ] Sensitive data masked

---

# 17. API Versioning

## Goal

Maintain backward compatibility.

## Example

```
/api/v1/users

/api/v2/users
```

## Requirements

- Version routes
- Deprecation strategy
- Documentation for each version

## Checklist

- [ ] Version prefix
- [ ] Deprecated versions identified
- [ ] Migration plan

---

# 18. Safe API Documentation

## Goal

Avoid exposing sensitive information.

## Requirements

- Remove secrets
- Hide internal endpoints
- Example tokens only
- Authentication examples
- Security schemes documented

## Checklist

- [ ] No secrets
- [ ] Authentication documented
- [ ] Public endpoints only

---

# 19. Security Testing

## Goal

Continuously verify API security.

## Automated Tests

- Authentication
- Authorization
- Validation
- Rate limiting
- SQL Injection
- XSS
- CSRF
- Broken access control

## Tools

- OWASP ZAP
- Burp Suite
- Postman
- PHPUnit / Pest
- Laravel Dusk

## Checklist

- [ ] Penetration testing
- [ ] Static analysis
- [ ] Dependency scanning
- [ ] Security CI pipeline

---

# 20. Regular Updates

## Goal

Reduce vulnerabilities.

## Requirements

Update

- Laravel
- PHP
- Composer packages
- Docker images
- Operating system
- Nginx
- Database server

## Checklist

- [ ] Monthly updates
- [ ] Security patches
- [ ] Dependency audit

---

# 21. Secrets Management

## Goal

Protect application secrets.

## Requirements

Never store:

- API keys
- JWT secrets
- Database passwords
- Encryption keys

inside source code.

Use:

- Environment variables
- Secret manager
- Vault solutions

## Checklist

- [ ] Secrets in .env
- [ ] .env excluded from Git
- [ ] Secret rotation policy

---

# 22. Monitoring & Incident Response

## Goal

Detect attacks quickly.

## Monitor

- Failed logins
- High request rates
- Token abuse
- Server errors
- Privilege escalation
- Suspicious IPs

## Checklist

- [ ] Alerting configured
- [ ] Intrusion detection
- [ ] Incident response plan

---

# Laravel-Specific Recommendations

## Middleware

- Authenticate
- Authorize
- Throttle
- CSRF
- Force HTTPS

## Features

- Policies
- Gates
- Form Requests
- Sanctum or Passport
- Encryption
- Queues
- Signed URLs

---

# OWASP API Security Top 10 Mapping

| Risk | Covered |
|-------|---------|
| Broken Object Level Authorization | ✅ |
| Broken Authentication | ✅ |
| Broken Object Property Level Authorization | ✅ |
| Unrestricted Resource Consumption | ✅ |
| Broken Function Level Authorization | ✅ |
| Unrestricted Access to Sensitive Business Flows | ✅ |
| Server-Side Request Forgery (SSRF) | ✅ |
| Security Misconfiguration | ✅ |
| Injection | ✅ |
| Unsafe Consumption of APIs | ✅ |

---

# Final Security Checklist

## Authentication

- [ ] Strong authentication
- [ ] MFA
- [ ] Secure password hashing

## Authorization

- [ ] RBAC
- [ ] Policies
- [ ] Ownership checks

## Transport

- [ ] HTTPS only
- [ ] HSTS
- [ ] TLS 1.3

## Input

- [ ] Validation
- [ ] Sanitization
- [ ] Parameterized queries

## Tokens

- [ ] Expiration
- [ ] Revocation
- [ ] Rotation

## Sessions

- [ ] Secure cookies
- [ ] Session regeneration
- [ ] Logout invalidation

## Security

- [ ] CSRF protection
- [ ] Rate limiting
- [ ] Login throttling
- [ ] Security headers
- [ ] CORS restrictions

## Data

- [ ] Encryption at rest
- [ ] Encryption in transit
- [ ] Secrets management

## Monitoring

- [ ] Logging
- [ ] Auditing
- [ ] Alerts

## Maintenance

- [ ] Regular updates
- [ ] Dependency scanning
- [ ] Penetration testing
- [ ] Security documentation
- [ ] API versioning
- [ ] Safe error handling

---

# Conclusion

A secure API is built through multiple layers of defense rather than relying on a single mechanism. By implementing strong authentication, strict authorization, encrypted communications, comprehensive input validation, secure session and token management, proper logging, continuous monitoring, regular updates, and routine security testing, your API will be significantly more resilient against modern threats while aligning with OWASP API Security best practices.
