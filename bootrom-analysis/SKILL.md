---
name: bootrom-analysis
description: Analyze already-obtained Boot ROM binaries and public boot evidence with reproducible static and dynamic methods. Use when reconstructing reset flow, boot-source selection, image parsing, trust decisions, memory and peripheral interactions, recovery paths, or firmware handoff contracts through command-line workflows in Ghidra, IDA Pro, Capstone, or Rizin. Do not use to acquire or dump ROM, defeat readout or debug protections, extract secrets, bypass access controls, or develop exploits.
---

<!-- SPDX-License-Identifier: MIT OR MulanPSL-2.0 -->

# Boot ROM Analysis

Use this skill as a method for reconstructing Boot ROM behavior, not as a target
dossier. Keep every real image, trace, disassembly, address, identifier, and
target-specific conclusion outside this skill package and its public history.

This skill starts after ROM acquisition. Do not provide methods for entering or
defeating chip-specific readout modes, debug locks, access controls, fuses, or
physical protections.

## Establish Authority and Scope

Choose one input mode before target-specific analysis:

1. **Artifact mode:** the user supplies an already-obtained binary or other private
   artifact and confirms authority to use it. Record provenance without copying
   restricted material into public notes.
2. **Public-materials mode:** no private artifact or authority is available. Search
   only lawful public documentation, public source code, papers, and licensed
   samples when network tools are available, and cite each source. Do not seek
   leaked dumps or material with unverifiable provenance. If browsing is
   unavailable, ask the user for public links or an authorized artifact.
3. Record the permitted methods, research purpose, disclosure audience, and stop
   conditions. Authorization for analysis does not imply authorization to publish.
4. Check applicable contracts, confidentiality terms, export restrictions, and
   local reverse-engineering or anti-circumvention rules. Do not claim that one
   authorization or method is lawful in every jurisdiction.
5. Keep private artifacts offline and isolated by default. Never upload an image,
   trace, or analysis database to a public scanner, decompiler, or AI service.

Public-materials mode may produce cited hypotheses and a materials request, but it
must not claim binary-level findings without a binary or equivalent direct evidence.
Do not invoke binary-analysis tools in this mode when no authorized binary exists.

## Check Agent Capabilities

Assume command-line and scripting access, not GUI control. Before using a tool:

- discover the available executable, library/API, version, license, plugins, and
  local help with read-only checks;
- do not install software, activate a license, open a GUI, attach a debugger, or
  access hardware unless that action is available and authorized;
- use GUI interaction only when an explicit desktop-control capability exists;
  otherwise provide clearly labeled user steps or use a headless/API alternative;
- distinguish `EXECUTED` tool output from `USER-PROVIDED` evidence and `PROPOSED`
  commands. Never claim that a command, GUI action, trace, or experiment ran when
  it did not.

If private-artifact isolation cannot be verified, do not process the artifact;
report the missing safeguard instead.

## Preserve the Artifact and the Questions

- In artifact mode, keep the received artifact read-only. Analyze a working copy and record each
  extraction, concatenation, byte swap, decompression, or rebasing transform.
- Record an internal content digest, acquisition context, image length, and tool
  versions. Do not put real digests or filenames in this skill or a public report.
- Begin with concrete questions such as reset control flow, boot-source fallback,
  image-loading boundaries, trust decisions, recovery behavior, or firmware
  handoff state. Do not attempt to label every byte without a research need.
- Keep file offset, physical storage position, and processor-visible address as
  separate coordinate systems until evidence establishes a translation.

Read the relevant reference directly from this file:

| Need | Read |
| --- | --- |
| Plan the complete iterative analysis and its stage gates | [analysis-workflow.md](references/analysis-workflow.md) |
| Use Ghidra, IDA Pro, Capstone, Rizin, or equivalents through CLI/API | [tool-guides.md](references/tool-guides.md) |
| Recover execution model, mapping, control flow, MMIO behavior, and data flow | [static-reconstruction.md](references/static-reconstruction.md) |
| Design emulation, tracing, or authorized hardware observations | [dynamic-validation.md](references/dynamic-validation.md) |
| Maintain evidence, report uncertainty, and redact public material | [evidence-and-reporting.md](references/evidence-and-reporting.md) |

## Analyze with Competing Hypotheses

Use this loop rather than treating analysis as a one-way disassembly task:

1. Inventory the artifact and define the behavior to recover.
2. Build competing candidates for instruction set, word width, byte order,
   execution mode, load base, aliasing, and code/data boundaries.
3. With an available CLI/API, create a separate database or output set for each candidate.
   Record tool version, loader, language/processor selection, and analysis options.
4. Score candidates using alignment, valid control flow, plausible entry behavior,
   stack and early-memory use, cross-references, and address consistency.
5. Grow a minimal control-flow graph from high-confidence entry and vector seeds.
   Keep undecoded, ambiguous, and unreachable regions explicit.
6. Name routines by observed behavior, such as polling a state change or parsing a
   bounded record. Do not invent original symbols or transfer labels by analogy.
7. Cluster external accesses by address locality, width, direction, ordering, and
   call context. Infer peripheral and boot-media classes from behavior, not from
   one constant or string.
8. Follow data from media reads through bounds checks, transforms, loading,
   integrity or identity decisions, policy decisions, and final handoff.
9. Select the smallest experiment that distinguishes the highest-impact competing
   hypotheses. Execute it only with an authorized callable capability; otherwise
   return it as `PROPOSED`.

Do not equate decodable bytes with code, a parsed format with authenticated
content, or absence of an observation with proof that behavior is absent.

## Use an Evidence Vocabulary

Label every material claim:

- `OBS`: directly observed bytes, control flow, access, or trace event.
- `INF`: an inference supported by multiple observations.
- `ASM`: a temporary assumption required to continue.
- `ALT`: a competing explanation that remains viable.
- `UNK`: an unexplained region, transition, or dependency.

For each claim, record its evidence IDs, coordinate system, transforms, dependent
assumptions, supporting and contradicting observations, confidence, and the next
experiment most likely to distinguish alternatives. Prefer behavior-neutral names
until an external interface or algorithm is independently established.

## Respect Security and Disclosure Boundaries

- Characterize trust and access-control boundaries without trying to defeat them.
  Do not turn a finding into an exploit, bypass procedure, unlock sequence, fault
  parameter search, persistence mechanism, or privilege-escalation path.
- Record the presence and role of secret-bearing storage only at an abstract level.
  Do not locate, extract, reconstruct, expose, test, or publish secret material or
  device-unique values.
- If analysis reveals an apparently bypassable security boundary or an undisclosed
  vulnerability, stop operational detail and move to minimal, coordinated
  disclosure. Preserve evidence in a controlled channel.
- Use only synthetic, self-authored, or suitably licensed artifacts in examples.
  Renaming a real target or altering its identifiers does not make it synthetic.

Target-specific working notes may contain the exact coordinates needed for an
authorized analysis, but keep them in the user's controlled workspace. Before any
public output, apply the reporting reference and remove identifying, proprietary,
secret-bearing, and operationally exploitable detail.

## Deliver an Auditable Result

For an authorized private analysis, deliver only the artifacts needed by the
agreed questions: provenance and transform ledger, hypothesis matrix, control-flow
and behavior index, abstract memory and external-access model, boot state machine,
image and trust-decision data flow, experiment records, evidence ledger, and open
questions.

Keep conclusions proportional to evidence. State confidence, counterevidence,
unobserved paths, model limitations, and hardware-dependent gaps. A public summary
should retain only non-identifying behavior categories, evidence strength, risk
classification, and non-operational recommendations.
