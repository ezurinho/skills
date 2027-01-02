---
name: device-identity
description: Explains how DocVault generates and validates visitor DeviceId values. Use when changing UserController, UserRead, or UserWrite.
---
# Device Identity

## Rules
- Device IDs are `DV-` plus a number, starting at `DV-1000`.
- Each new ID is the last inserted user's number plus one.
- Usernames must be unique (`add-user` returns `409 Conflict` otherwise).
- `get-user/{id}` matches either the `DeviceId` or the username.
- The database has only a non-unique index on `DeviceId`, so uniqueness is not enforced by the database. Do not build features that assume it is.
