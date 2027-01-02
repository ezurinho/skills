---
name: usb-device-authoring
description: Complete, port, refactor, or review no_std USB device-controller backends for the usb-device crate from a verified register layer and HAL-owned peripheral. Use when implementing UsbBus, endpoint allocation, packet RAM, FIFOs, descriptors, EP0, polling or interrupts, reset and suspend, DMA or cache safety, HAL integration, controller-backend bring-up examples, or hardware-in-the-loop tests. Hand off a missing peripheral ownership structure to embedded-hal-authoring. Do not use for USB host controllers, portable USB class and protocol implementations, or application examples that only consume an existing backend.
---

<!-- SPDX-License-Identifier: MIT OR MulanPSL-2.0 -->

# USB Device Authoring

Implement the controller-facing layer below `usb-device`. Keep the crate contract,
the USB protocol, and controller-specific behavior as three separate sources of
truth. Do not infer register semantics, clocks, PHY setup, or errata from another
controller.

Assume the target's register-writing layer and hardware-manual conclusions have
already been verified. Given those inputs and a HAL-owned USB peripheral, carry
the work through a complete, usable controller backend rather than stopping at a
design sketch.

## Establish the Baseline

- Read the target `Cargo.lock` and source. Record the exact `usb-device` revision,
  controller revision, speed, endpoint limits, execution contexts, and supported
  chips before designing the backend.
- Default to released `usb-device v0.3.2` only when the project does. The surveyed
  development revision `5d6c437` has incompatible builder, control-buffer, and
  synchronization behavior despite retaining the same package version.
- Limit this skill to device-controller support and its HAL integration. Leave
  reusable CDC, HID, MIDI, DFU, MSC, vendor protocol, and other class behavior in
  class crates. Leave USB Host, OTG host mode, and application/BSP examples that
  only compose an existing backend and class out of scope.
- Require a reference manual or vendor programming guide for every hardware
  claim. Label conclusions as **CONTRACT**, **HARDWARE FACT**, **PROJECT
  PRACTICE**, or **ASSUMPTION**.

## Check the Required Inputs

Proceed with implementation when all of these are available:

- verified register access and documented side effects for the USB controller,
  packet memory, PHY, clock/reset, VBUS, attach, and interrupt status;
- a HAL-owned structure that proves unique ownership of the USB peripheral and
  every required pin, clock, reset, PHY, interrupt, and static memory resource;
- exact `usb-device`, PAC/HAL, target, feature, MSRV, and execution-model policy;
- a buildable target crate or an explicit destination for the new backend.

If register knowledge exists but the owned peripheral structure does not, hand
off that bounded prerequisite to `embedded-hal-authoring`. The handoff must list
the resource tokens to consume, valid instances and pins, clock/reset proof,
constructor and release expectations, IRQ ownership, and any singleton memory.
Resume this workflow when that HAL-owned type is available. Do not replace the
missing ownership layer with raw singleton access, fabricated PAC tokens, or a
broad unsafe constructor.

Private endpoint allocation, transfer state, event latches, packet-memory
ownership, and `UsbBus` synchronization remain this skill's responsibility; do
not hand those implementation details back to the HAL skill.

## Deliver the Whole Backend

Unless the target repository deliberately splits them, complete all of these:

- crate/module wiring, dependencies, features, public exports, and supported-chip
  gates;
- the bus constructor over the provided owned HAL peripheral;
- capability tables, transactional endpoint allocation, immutable allocation
  records, runtime state, and event latches;
- FIFO/PMA/DPRAM/descriptor storage, alignment, access-width, and DMA/cache
  ownership code required by this controller;
- every required `UsbBus` method, EP0 adaptation, address timing, reset,
  stall/unstall, suspend/resume behavior, and any explicitly scoped extension
  such as post-configuration enable or remote wake;
- one declared polling/interrupt architecture and all required ISR capture,
  binding, masking, acknowledgement, and synchronization glue;
- a minimal device example plus an upstream `test_class` firmware example;
- allocation/state tests, target build coverage, HIL instructions, support
  matrix, safety comments, and user-facing initialization documentation.

Do not call a trait stub, compile-only skeleton, CDC-only demo, or enumeration-only
path complete. Unsupported hardware capabilities may remain explicit, but every
capability advertised by the backend must have implementation and verification.

## Follow the Implementation Workflow

1. Inventory the IP before coding: endpoint count, direction and type pairing,
   maximum packet sizes, speed, EP0 rules, FIFO or packet-memory topology,
   descriptor alignment, address timing, event-clear semantics, attach/VBUS/PHY,
   reset and suspend behavior, DMA visibility, cache, and errata.
2. Choose one controller model: indexed or per-endpoint FIFO, dedicated DPRAM or
   PMA, or descriptor/DMA engine. Define immutable allocation metadata separately
   from mutable transfer state and latched events.
3. Define backend synchronization. Consume the provided HAL-owned USB structure
   and any one-time packet-memory token in a safe constructor. Select exactly one
   stack execution model: foreground only, complete stack in the USB interrupt,
   or a minimal event-capture ISR plus foreground stack.
4. Implement allocation transactionally. Validate the complete request and its
   packet-memory cost before modifying bitmaps, pairing state, or bump pointers.
5. Implement `enable` and `reset` from the saved allocation plan. Configure and
   prime EP0 before attach; put nonzero endpoints into the controller's required
   pre-configuration state and add a reachable post-configuration hook when the
   IP needs it. Because `v0.3.2` has no configuration callback, integration glue
   must call that hook exactly once per configuration epoch.
6. Implement single-packet `read` and `write`, stall control, address timing, and
   `poll` event retention. Treat real zero-length packets as data, not as absence.
7. Integrate clock, PHY, VBUS, pins, interrupt binding, and disconnect behavior
   at the HAL boundary without hiding board policy in the portable bus driver.
8. Verify contracts on the host where possible, then enumerate and stress the
   exact silicon. Do not claim suspend power, remote wake, DMA coherence, or
   high-speed support without target evidence.

For a review, report findings before edits in this order: soundness or memory
corruption, lost packets or incorrect control transfers, concurrency and cache,
reset or power lifecycle, contract errors, then maintainability. Use **Critical**,
**High**, **Medium**, and **Low** consistently.

## Apply the Non-Negotiable Rules

### Allocation and Lifecycle

- USB directions are host-centric: OUT is host to device; IN is device to host.
- Allocate only before `enable`. Automatic allocation starts at endpoint 1.
  Exact `0x00` and `0x80` requests must both succeed for EP0 even when hardware
  shares one control block. Reject invalid address bits and indexes above both
  the controller limit and the 16-bit event-mask limit.
- Check direction capability, paired-direction type constraints, transfer type,
  speed-specific MPS, FIFO capacity, descriptor slots, alignment, and total
  packet memory before committing an allocation. Return the most specific
  `UsbError`; never leak a partial allocation after failure.
- Keep the allocation plan across bus reset. Reset address to zero, cancel or
  flush transfers, clear stall and stale events, restore DATA0/toggle state, and
  rebuild the enumeration-ready endpoint state. Re-arm nonzero OUT endpoints only
  when valid before configuration; otherwise repeat the documented configuration
  hook after the device next reaches Configured. Clear the configuration-epoch
  guard on reset, deconfiguration, or disconnect, but not on ordinary suspend.
- Decide `QUIRK_SET_ADDRESS_BEFORE_STATUS` from measured or documented hardware
  behavior. Do not cargo-cult another controller's choice.

### Packets, Events, and EP0

- `write` queues exactly one IN packet. Return `WouldBlock` while hardware owns
  the previous buffer and `BufferOverflow` when the packet exceeds capacity.
- `read` returns exactly one OUT or SETUP packet. Return `WouldBlock` only when no
  packet exists, `Ok(0)` for a received ZLP, and `BufferOverflow` without silently
  truncating. Consume or preserve an oversized packet according to a documented,
  recoverable controller rule.
- Keep `ep_out` and `ep_setup` asserted until `read` consumes the packet. Report
  each `ep_in_complete` once. Latch W1C, read-to-clear, or overwrite-prone events
  before acknowledging them. Do not clear a packet event merely because `poll`
  observed it.
- Let `usb-device` own standard requests and the generic control state machine.
  Add only the smallest EP0 adapter required by controller CSR/FIFO semantics.
  A new SETUP must preempt the old control transfer; test short packets, required
  ZLPs, early status, stall recovery, and both address timings.
- Clearing a stall must restore the controller's specified data-toggle and OUT
  receive state. Host-provided endpoint addresses must never cause indexing
  panics or out-of-bounds register access.

### Safety and Concurrency

- Released `v0.3.2` requires a genuinely `Sync` bus: endpoint handles call the
  backend through shared references. `AtomicPtr` publication in the allocator
  does not synchronize register state, buffers, or interrupts.
- A critical section proves only the contexts it excludes. State explicit
  assumptions for multiple cores, nested IRQs, DMA, cache, and any singleton
  statics. Keep an indexed endpoint selector and the dependent CSR/FIFO access in
  one protected transaction.
- Use volatile access for MMIO and special packet RAM, but never treat volatile as
  a cache protocol or memory barrier. Clean data before DMA ownership transfer,
  invalidate before CPU reads, use required fences, and avoid cache-line sharing
  between independently owned descriptors or buffers.
- Centralize `unsafe` around verified addresses, layout, aliasing, alignment,
  lifetimes, one-time ownership, and hardware handoff. Explain each invariant in
  a `SAFETY` comment; do not add `unsafe impl Sync` merely to satisfy the trait.
- Implement `suspend` and `resume` only to the level actually supported. Polling
  must remain capable of detecting resume. Generate remote wake only after the
  host has enabled it and the hardware timing requirements are satisfied.

## Load Exactly the Needed Reference

All references are self-contained and one level below this file. Load only the
files needed for the current controller or review.

| Need | Read |
| --- | --- |
| Exact `UsbBus`, allocator, `PollResult`, class, or EP0 contract | [references/usb-device-contract.md](references/usb-device-contract.md) |
| Controller inventory, allocation, reset, EP0, and method design | [references/controller-architecture.md](references/controller-architecture.md) |
| `Sync`, ISR, MMIO, packet RAM, DMA, cache, and `unsafe` | [references/concurrency-and-memory.md](references/concurrency-and-memory.md) |
| Enumeration, protocol, stress, HIL, and debugging | [references/testing-and-debugging.md](references/testing-and-debugging.md) |
| Patterns and cautions from six existing controller drivers | [references/six-driver-survey.md](references/six-driver-survey.md) |
| Primary specifications, crate source, API docs, and example links | [references/official-sources.md](references/official-sources.md) |

## Validate the Result

1. Format, lint, and compile every affected chip, feature, target, class example,
   and supported `usb-device` version under the repository's MSRV policy.
2. Unit-test allocation rollback, endpoint pairing, packet-memory boundaries,
   event retention, reset replay, address validation, and register encodings.
3. Enumerate with the upstream `test_class` and host tests. Capture descriptors
   and control transfers before debugging class traffic.
4. Exercise ZLP and exact-MPS boundaries, back-to-back OUT, simultaneous endpoint
   completions, stall/clear-stall, reset during traffic, disconnect/reconnect,
   suspend/resume, and endpoint-memory exhaustion.
5. Stress the declared foreground/IRQ/multicore/DMA execution model. Use a USB
   protocol analyzer, hardware trace, or register snapshots for timing and
   ownership claims that software logs cannot prove.

Return a support matrix and remaining hardware-dependent gaps with the change.
Do not turn untested paths into unconditional capability claims.
