---
name: my-verilator
description: Lint Verilog/SystemVerilog and build or run simulations with Verilator. Use for RTL lint checks, testbench compilation and execution, temporary simulation experiments, C++ simulation harnesses, reproducible simulation scripts, and Verilator command or diagnostic questions. Respect an explicitly requested alternative simulator.
---

# Verilator usage

This skill covers tool invocation simulation setup and scripting. Project `AGENTS.md`,
other skill or user instructions determine when checks are required and what to do about findings.

## Shared setup

- Check `verilator --version`; verify version-sensitive options against the
  matching [Verilator manual](https://verilator.org/guide/latest/).
- Lint requires Verilator. Building a simulator also requires GNU Make and a
  C++ compiler; `--timing` requires compiler support for C++20 coroutines.
  The examples below use Bash and GNU `timeout`.
- Select the top explicitly with `--top-module`. For RTL lint, select the DUT;
  for simulation, select the testbench or the DUT driven by a C++ harness.
- Preserve source dependency order (packages before users), include directories,
  defines, language settings, and elaboration parameters. Pass include paths as
  `-Ipath`, defines as `-DNAME=value`, and top parameters as `-GNAME=value`.
  Quote each whole argument when needed, for example `"-GWIDTH=16"`.
- Use `-Wall` for lint diagnostics and `--assert` when assertions should execute.
  Use `--timing` for delays and supported timing controls. `--no-timing` changes
  semantics; it is not an interchangeable way to resolve timing errors.
- Do not introduce warning suppressions unless explicitly requested by the user
  or specified by project instructions. This includes `-Wno-*`, source
  `lint_off` annotations, and waiver files. `-Wno-fatal` keeps warnings visible
  but changes their exit behavior; likewise use it only when explicitly stated.
  Preserve existing project settings without extending their scope.
- Keep generated C++ and binaries in a dedicated output directory. Separate
  testbenches and configurations to avoid reusing incompatible build products.

## Workflow 1: Standalone lint, compilation, and simulation

Use direct commands for temporary experiments or checking an implementation idea.
Sources and testbenches may reside anywhere, including separate temporary
directories; no project layout or project-root working directory is required.
Before using an example, set `dut_source`, `testbench_source`, or `harness_source`
as needed to the actual absolute file paths. Adjust the source list and top for
the experiment, keeping paths and options explicit in the command or shell arrays.
Use absolute include paths as well when running from an arbitrary directory.

### Lint only

```bash
sources=("$dut_source" "$testbench_source")
verilator --lint-only -Wall --timing --assert \
  --top-module tb_top "${sources[@]}"
```

`--lint-only` checks the sources without building a simulator. An existing source
list may be supplied with `-f sources.f`: relative paths inside `-f` files are
relative to the invocation directory; `-F` resolves them relative to the list
file. Preserve the project's convention when using nested lists.

### Self-contained SystemVerilog testbench

```bash
build_dir="$(mktemp -d "${TMPDIR:-/tmp}/verilator-idea.XXXXXX")"
sources=("$dut_source" "$testbench_source")
verilator --binary --timing --assert -Wall -j 2 \
  --top-module tb_top --Mdir "$build_dir" -o sim \
  "${sources[@]}" &&
  timeout --kill-after=5s 30s "$build_dir/sim" +verilator+seed+1
```

`--binary` generates the main program and builds the executable; timing support
is implied and made explicit here. The testbench supplies stimulus and a
termination condition such as `$finish`; `$fatal` can signal failure. Runtime
plusargs belong on the executable invocation, not the Verilator build command.
The timeout is a wall-clock bound, not simulated time.

### Simulation with a C++ harness

When creating or adapting a harness, read
[C++ harness examples](references/cpp-harness.md) for combinational and clocked
DUTs, runtime arguments, result checks, and handling scheduled timing events.
The harness may be an existing file or a temporary program for an experiment.

```bash
build_dir="$(mktemp -d "${TMPDIR:-/tmp}/verilator-cpp.XXXXXX")"
sources=("$dut_source")
verilator --cc --exe --build --timing --assert -Wall -j 2 \
  --top-module dut --prefix Vdut --Mdir "$build_dir" -o sim \
  "${sources[@]}" "$harness_source" &&
  timeout --kill-after=5s 30s "$build_dir/sim" +verilator+seed+1
```

Use the prefix expected by the harness (`Vdut.h` in this example). Pass C++
source paths absolutely so generated Makefiles can find them from `--Mdir`.
The harness owns clock/input driving, evaluation, termination, and exit status.
For timed designs, it must advance time and process scheduled events; compilation
with `--timing` does not supply a custom harness's event loop. It must also pass
`argc`/`argv` to the Verilator context for runtime options to take effect.

Check compilation and execution results separately. A successful build only
establishes that the simulator compiled. Runtime exit status and the testbench's
checks establish the simulation result; timeout termination is not a pass.

## Workflow 2: Reproducible project simulations

Store the build and run commands in a project script. Extend an existing project
script when suitable, or copy [assets/run-verilator.sh](assets/run-verilator.sh)
to `scripts/run-verilator.sh` and adapt its configuration block.

The template supports lint and a SystemVerilog testbench with generated main.
For a C++ harness, replace its `--binary` build with the `--cc --exe --build`
form above, add absolute harness paths, and set the expected model prefix.

Keep all simulation inputs either in script arguments or defined in the script:
top, ordered sources or checked-in file lists, includes, defines, elaboration
parameters, build options, seed, runtime arguments, timeout, and data-file paths.
Do not rely on shell history, a caller's working directory, or undocumented
environment variables. Define required toolchain/environment setup alongside the
script; a fixed seed alone does not guarantee identical results across toolchains.

The template resolves the root from its own location, runs from that root,
retains a fresh output directory per invocation, and logs the actual commands,
Verilator version, and output. `set -euo pipefail` preserves failures through
`tee`. Configure the testbench's waveform/output paths under the printed run
directory if it produces additional artifacts; runtime data paths resolve from
the project root. Keep generated output out of version control.

After adapting the template, examples are:

```bash
bash scripts/run-verilator.sh lint
bash scripts/run-verilator.sh run 123 2 +test=smoke
# Arguments: mode, seed 1–2147483647, positive build-job count, extra runtime args.
```

Keep project-specific plusargs in the script or supply them explicitly as above.
Record the script invocation with its arguments, source revision, and relevant
toolchain versions when retaining a result for reproduction. The saved commands
log records the effective seed and runtime arguments.

## Authoritative references

- [Compiler options](https://verilator.org/guide/latest/exe_verilator.html):
  linting, build modes, source lists, warning controls, parameters.
- [Runtime options](https://verilator.org/guide/latest/exe_sim.html): simulator
  arguments, including `+verilator+seed+VALUE` (zero requests a random seed).
- [C++ example](https://verilator.org/guide/latest/example_cc.html) and
  [model integration](https://verilator.org/guide/latest/connecting.html):
  harness lifecycle and timing integration.
