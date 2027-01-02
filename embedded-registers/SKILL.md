---
name: embedded-registers
description: Design, implement, refactor, or review bare-metal Rust MMIO register foundations, including PAC versus handwritten register blocks, volatile access, typed bitfields, layout and address validation, register side effects, atomic set/clear aliases, ownership tokens, unsafe MMIO boundaries, and clock/reset control. Use when working on no_std HAL/PAC/runtime register layers or investigating hardware-facing bugs below embedded-hal trait implementations.
---

<!-- SPDX-License-Identifier: MIT OR MulanPSL-2.0 -->

# Embedded Register Foundations

Design the layer that makes hardware registers accessible before designing a
driver API. Keep hardware facts, Rust aliasing facts, and concurrency facts
separate.

## Set the boundary

- Treat this skill as responsible for MMIO representation, access semantics,
  ownership boundaries, clock/reset sequencing, and verification.
- Do not define `embedded-hal` trait semantics; route those to the HAL or
  driver-design skill.
- Do not design reset vectors, trap entry, linker scripts, or startup; route
  those to a runtime/startup skill.
- Read the target manifest, generated PAC inputs, reference manual, runtime,
  and existing tests before proposing a register API.
- Record the chip, revision, address map, execution model, and all concurrent
  register writers. Do not guess offsets, reset values, side effects, or clock
  formulae.

## Choose an implementation shape

1. Prefer a maintained PAC when it exposes the needed device revision and its
   generated access semantics are understood. Keep the PAC behind HAL types
   where a stable higher-level API is needed.
2. Use handwritten MMIO only when no suitable PAC exists, the required block is
   deliberately small, or a verified device-specific wrapper is needed.
3. Use `#[repr(C)]`, explicit reserved gaps, and access-restricted field types
   for every handwritten block. Treat the block as an ABI layout contract.
4. Use typed register values and field methods to preserve unrelated bits and
   constrain encodings. Keep W1C, read-clear, write-only, trigger, and FIFO
   registers out of generic read-modify-write helpers.
5. Keep raw-address conversion in a small, auditable runtime/BSP boundary.
   Make bypass constructors `unsafe` and document address, lifetime, aliasing,
   clock, and execution-context preconditions.

Read the appropriate direct reference before acting:

| Need | Read |
| --- | --- |
| Select PAC, handwritten MMIO, or a wrapper; plan module boundaries | [references/architecture.md](references/architecture.md) |
| Declare a block, reserved gaps, typed fields, and address mapping | [references/register-layout.md](references/register-layout.md) |
| Implement volatile reads/writes, W1C, read-clear, FIFO, RMW, or aliases | [references/access-semantics.md](references/access-semantics.md) |
| Establish tokens, lifetimes, `Send`/`Sync`, or raw-pointer safety | [references/ownership-and-unsafe.md](references/ownership-and-unsafe.md) |
| Gate/reset/configure a peripheral or coordinate teardown | [references/clock-reset.md](references/clock-reset.md) |
| Add layout, bitfield, host, target, or race-focused checks | [references/testing.md](references/testing.md) |
| Compare patterns with five audited Rust HAL snapshots | [references/five-hal-register-survey.md](references/five-hal-register-survey.md) |
| Verify an external API, Rust primitive, or primary source | [references/official-sources.md](references/official-sources.md) |

## Apply non-negotiable rules

- Use volatile MMIO access or an accessor proven to use it. Do not access a
  hardware register through ordinary loads/stores.
- Mark fields RO, RW, WO, W1C, read-clear, or trigger-only according to the
  manual. Do not model a destructive-read or write-only register as ordinary
  `RW` merely for convenience.
- Treat `RO/RW/WO`, generated derives, and typed bitfields as access-shape
  controls only. Do not treat them as proof of address validity, unique
  ownership, atomicity, interrupt safety, multicore safety, or electrical
  correctness.
- Treat every RMW as a concurrency operation. Prefer hardware SET/CLEAR/TOGGLE
  aliases; otherwise use a synchronization mechanism shared by every writer,
  or prove one exclusive owner for the whole register.
- Keep a critical section short and never assume it blocks DMA, peripheral
  updates, or another core unless the platform proof says so.
- Write exact masks to W1C registers. Do not read them and write the result
  back unless the manual explicitly requires it.
- Write output latches before enabling output drive when the pad can glitch.
- Keep clock enable, reset release, status waits, and rollback in one documented
  sequence. Do not hand out a driver before its clock/reset invariant holds.
- Use `unsafe` only at a boundary with a local `SAFETY:` explanation. Do not
  make a safe constructor from a raw MMIO address repeatable.

## Review and implement in order

1. Map each block and each field to a primary hardware source. State access
   type, reset value, side effect, and concurrent writers.
2. Declare the layout and add reserved gaps. Add host offset and size tests
   before relying on the block at a fixed address.
3. Implement register-value types or generated bitfields. Test masks, enum
   encodings, bounds, and W1C/write-only behavior without touching hardware.
4. Centralize address mapping and resource acquisition in runtime/BSP tokens.
   Pass typed instances or borrows into drivers rather than raw addresses.
5. Implement access operations with the side-effect and concurrency rules above.
   Use aliases where hardware provides them.
6. Implement clock/reset sequencing before driver construction and teardown.
7. Review all `unsafe`, raw pointers, `Send`, `Sync`, `static mut`, RMW sites,
   and every path reachable from an ISR, DMA completion, or another core.
8. Run the checks in the testing reference and report hardware-dependent gaps.

## Report findings precisely

Order review findings by unsound aliasing/address/lifetime errors, destructive
side-effect or data-loss risks, incorrect clock/reset sequencing, layout/API
compatibility, then maintainability. Label claims as hardware-manual facts,
Rust-language facts, or project practices. State when a conclusion depends on
an unverified chip revision or execution model.
