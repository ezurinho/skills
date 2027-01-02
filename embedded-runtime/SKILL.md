---
name: embedded-runtime
description: Design, implement, refactor, or review vendor- and SoC-specific Rust *-rt startup crates for bare-metal ROM, boot-stage, SPL, and firmware images. Use when working on reset entry, linker scripts, boot headers, memory initialization, entry and interrupt macros, trap vectors, PLIC/CLIC, privilege setup, cache/DMA boundaries, or multicore hart startup. Do not use for async executors, operating systems, schedulers, or general application runtimes.
---

<!-- SPDX-License-Identifier: MIT OR MulanPSL-2.0 -->

# Embedded Runtime Startup Crates

Treat this skill as guidance for a vendor/SoC startup crate, not an async executor,
an OS, or a portable runtime abstraction. Keep portable drivers independent of it.

## Establish the Contract First

1. Identify the boot stage, ROM/loader handoff, selected SoC, hart/core, ISA,
   privilege level, memory map, image format, and Rust toolchain.
2. Read the root workspace manifest, runtime manifest, final-image build script,
   generated linker script, startup assembly, and every selected feature path.
3. Obtain addresses, reset state, header fields, CSR semantics, interrupt routing,
   cache policy, and secondary-core sequence from the target manual or verified PAC.
   Never infer them from another SoC.
4. State what the boot loader has already initialized: stack, data, BSS, clocks,
   caches, MMU/PMP, interrupt masks, privilege, and secondary harts.

Use these references directly from this file; do not follow reference-to-reference
links:

| Need | Read |
| --- | --- |
| Choose crate boundaries, names, and feature model | [architecture.md](references/architecture.md) |
| Implement/reset-order startup code | [startup-sequence.md](references/startup-sequence.md) |
| Generate or review linker scripts and final linking | [linker-contract.md](references/linker-contract.md) |
| Design entry, interrupt, or exception macros | [entry-macros.md](references/entry-macros.md) |
| Implement traps, vector tables, PLIC, or CLIC | [traps-and-interrupts.md](references/traps-and-interrupts.md) |
| Handle hart startup, privilege, cache, PMP, or DMA | [multicore-and-privilege.md](references/multicore-and-privilege.md) |
| Handle ROM headers, checksums, image layout, PBP, or SPL | [image-and-boot-protocol.md](references/image-and-boot-protocol.md) |
| Review unsafe boundaries or plan verification | [safety-and-testing.md](references/safety-and-testing.md) |
| Compare with the five supplied vendor runtime snapshots | [five-runtime-survey.md](references/five-runtime-survey.md) |
| Need authoritative material to verify hardware facts | [official-sources.md](references/official-sources.md) |

## Design Boundaries

- Name a concrete package vendor-rt when it serves a vendor family. Name a
  stage-specific package vendor-rom-rt, vendor-pbp-rt, or soc-spl-rt when that
  is its true contract. Reserve embedded-runtime for this skill, not a
  hardware-specific crate name.
- Make runtime depend on HAL/PAC/architecture support as needed; do not make the
  HAL depend on runtime. Keep drivers portable and free of boot/CSR assumptions.
- Make incompatible SoC, core, ISA-width, privilege, and image-format features
  compile-time errors. Do not leave a dummy start path selected by default.
- Keep the linker script, reset assembly, proc macros, ROM header, and target
  feature set in one documented contract. A correct build for a different core
  or stage is not evidence for this one.

## Implement a Closed Startup Protocol

Use a sequence justified by the boot protocol:

1. Enter from ROM/loader, mask interrupts, and select the executing hart.
2. Establish an ABI-aligned, per-hart stack.
3. Relocate or copy data only if the linker/loader contract requires it.
4. Clear exactly the initialized BSS range, preserving bss.uninit or retention.
5. Install vector/trap state before enabling its sources.
6. Apply required cache/MMU/PMP/FPU/vendor-CSR setup and barriers.
7. Construct unique peripheral/clock tokens and call the user entry ABI.
8. Halt or return only as the stage contract specifies.

Do not copy data merely because another runtime does. Do copy it when the linker
places it at a different load address and the loader does not perform relocation.
Do not enable interrupts before a valid trap target, controller state, and memory
visibility are established.

## Review in Risk Order

Report findings first, ordered by memory safety, boot/image corruption, trap or
interrupt loss, multicore race, ABI/link compatibility, and maintainability.

Check at least the following:

- Do startup symbols, linker entry points, section symbols, and proc-macro exports
  agree in spelling, ABI, return type, and feature gate?
- Are unsafe attributes, naked functions, global assembly, and link sections
  justified with local invariants and compatible with the declared toolchain?
- Does BSS clearing exclude stack, retained RAM, ROM handoff data, and explicitly
  uninitialized sections? Does data copying match VMA/LMA placement?
- Does each trap trampoline save exactly the registers represented by its C-layout
  frame, preserve alignment, and restore EPC/status before trap return?
- Are PLIC claim/complete, CLIC vectors, pending acknowledgement, priority, and
  per-hart context derived from the manual?
- Can a safe call duplicate peripheral tokens, expose raw MMIO aliases, or build
  a reference from unvalidated boot-loader pointers?
- Does every secondary hart receive a distinct stack and explicit release,
  visibility, cache, interrupt, and ownership protocol?

## Verify the Final Image

Run the strongest checks the repository supports:

1. Run format, target check, and clippy for every valid feature/core/ISA tuple.
2. Run host tests for header size/offset/CRC, linker-symbol arithmetic,
   proc-macro diagnostics, and pure trap-frame layout logic.
3. Inspect linked map and disassembly for reset, header placement, vector
   alignment, data LMA/VMA, BSS boundaries, and stack placement.
4. Build the final binary with the same linker-script contract used in deployment.
5. Run boot, exception, interrupt, cache/DMA, and multicore smoke tests on target
   hardware where such behavior is claimed.

Document assumptions and hardware-dependent gaps rather than manufacturing a
portable answer.
