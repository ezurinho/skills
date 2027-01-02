---
name: embedded-hal-authoring
description: Design, implement, migrate, refactor, or review Rust no_std hardware-abstraction-layer APIs using embedded-hal 1.0, embedded-hal-async, embedded-hal-nb, embedded-io, and embedded-io-async. Use when working on HAL-owned GPIO, I2C, SPI, UART, PWM, delay/time, peripheral ownership, typestate, errors, async IRQ/waker/DMA safety, features, MSRV, or HAL tests. Do not use for portable device-driver protocols, BSP application behavior, raw register-block definitions, or runtime/linker/startup work.
---

<!-- SPDX-License-Identifier: MIT OR MulanPSL-2.0 -->

# Embedded HAL Authoring

Author the safe, chip-facing layer above an existing PAC or verified MMIO layer.
Keep portable trait behavior exact, make hardware-specific configuration explicit,
and preserve ownership and concurrency invariants.

## Establish Scope

- Confirm the exact versions of the embedded trait crates, supported targets,
  chip features, `rust-version`, lints, CI, and execution models before changing
  public APIs.
- Treat the PAC or existing register-access layer as an input. Do not define raw
  register layouts, startup code, linker scripts, or board application policy in
  this skill's scope.
- Keep portable device-driver protocols out of the HAL. Expose standard traits
  and let portable drivers consume them.
- State assumptions that require the reference manual: clock source, pin mux,
  error flags, interrupt clearing, DMA reachability, cache, and timing.

## Follow the Authoring Workflow

1. Inspect the target crate, trait versions, feature matrix, ownership tokens,
   existing `split`/`free` APIs, error types, IRQ handlers, and tests.
2. Choose the public ownership model before implementing behavior. Consume
   peripheral/pin/clock evidence in constructors; return every non-`Copy`
   resource through `free`, `finish`, or `abort` when applicable.
3. Keep HAL-specific initialization, muxing, clocks, and configuration in
   inherent APIs. Implement portable traits only on a fully configured safe type.
4. Implement short, testable progress operations. Let blocking, nb, and async
   wrappers share their state machine without silently changing semantics by
   feature selection.
5. Verify trait contracts, error cleanup, cancellation, target builds, and the
   declared compatibility policy. Report hardware-dependent gaps rather than
   guessing.

For a review, report findings before edits in this order: soundness, trait
contract violations, data loss/deadlock/lost-wake risk, API compatibility, then
maintainability. Use **Critical**, **High**, **Medium**, and **Low** consistently.

## Apply the Non-Negotiable Rules

### Ownership and Typestate

- Acquire a peripheral token at most once in safe code. Keep raw-pointer entry
  points private or `unsafe` with explicit aliasing, lifetime, and clock
  preconditions.
- Use const generics or sealed capability traits for valid instances and pads.
  Use typestate only when it changes legal operations; offer erasure deliberately.
- Do not use typestate as a substitute for ISR, DMA, or multicore synchronization.
- Do not use `mem::forget` to discard a pin or peripheral token merely to satisfy
  a constructor shape.

### Bus and Stream Contracts

- Implement I2C through `transaction()`: preserve adjacent same-direction
  operations, emit a repeated START on direction change, NACK the final byte of
  a final read segment, attempt STOP on errors, and return only when the bus is
  idle.
- Make a HAL bus an exclusive `SpiBus`. Put chip-select locking and transaction
  cleanup in a distinct `SpiDevice` wrapper or an `embedded-hal-bus` adapter.
  Do not implement both roles on one ordinary MCU-bus type. Make `flush()` wait
  for the hardware's actual idle boundary.
- Use `embedded-io` for blocking UART and `embedded-io-async` for async UART;
  use `embedded-hal-nb::serial` only for genuine single-step polling. Make UART
  `flush()` wait for the documented TX completion boundary, not merely a FIFO
  write.

### Errors, Async, and DMA

- Preserve concrete hardware errors and map recognizable states to the relevant
  `ErrorKind`. Reserve `Infallible` for operations that cannot fail after valid
  construction.
- Give every potentially unbounded loop a documented blocking, deadline,
  hardware-timeout, budget, or cancellation policy. Never call an arbitrary
  iteration count a time duration.
- Use check/register/recheck (or a hardware-equivalent proof) for every async
  waiter. Maintain per-instance and, when needed, independent RX/TX waiter state.
  Clear only stale events permitted by the manual and define future-drop cleanup.
- Keep DMA buffers, descriptors, channels, cache maintenance, and cancellation
  under an explicit ownership protocol. Distinguish DMA completion, FIFO empty,
  and wire idle.

## Load Exactly the Needed Reference

All references are one level below this file. Load the relevant file directly;
do not infer a trait contract from project practice.

| Need | Read |
| --- | --- |
| Full API design or review | [references/checklist.md](references/checklist.md) |
| Naming and module boundaries | [references/naming.md](references/naming.md) |
| Constructors, `free`, sharing, SPI/I2C/UART boundaries | [references/interoperability.md](references/interoperability.md) and [references/predictability.md](references/predictability.md) |
| GPIO modes, erasure, and pin APIs | [references/gpio.md](references/gpio.md) |
| Trait status and authoritative source links | [references/official-contracts.md](references/official-contracts.md) and [references/official-sources.md](references/official-sources.md) |
| IRQ, async, DMA, cancellation, or multicore | [references/async-concurrency.md](references/async-concurrency.md) and [references/unsafe-boundaries.md](references/unsafe-boundaries.md) |
| Error, timeout, recovery, and cleanup | [references/error-handling.md](references/error-handling.md) |
| Cost or inlining claim | [references/zero-cost-abstraction.md](references/zero-cost-abstraction.md) |
| MSRV, features, or dependency policy | [references/msrv.md](references/msrv.md) |
| Tests, CI, examples, or HIL | [references/testing-ci.md](references/testing-ci.md) |
| Evidence from five existing HAL implementations | [references/five-hal-implementation-survey.md](references/five-hal-implementation-survey.md) |

## Validate the Result

Run the strongest checks supported by the repository:

1. Run formatting, host tests, and lint checks under the existing policy.
2. Check every supported chip/feature/target combination and examples that form
   part of the public API.
3. Test state transitions, trait protocol sequences, error cleanup, and async
   event order on the host where possible.
4. Build for the target; use hardware smoke tests or HIL for electrical timing,
   interrupt, DMA, and recovery claims.
5. Check MSRV and inspect optimized size or assembly before claiming zero cost.

Use [examples](examples/) as host-checkable contract examples, never as PAC or
board definitions to copy into a HAL.
