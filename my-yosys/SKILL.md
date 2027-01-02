---
name: my-yosys
description: Use Yosys for ASIC synthesis with Liberty libraries, generate Yosys and shell build scripts, reproduce project synthesis runs, and run temporary synthesis experiments. Excludes FPGA flows, writing RTL, and troubleshooting or repairing design errors.
---

# Yosys for ASIC synthesis

Use this skill to configure and run ASIC synthesis. FPGA synthesis, device flows,
and bitstream generation are outside its scope. Project instructions and user
choices own error handling, warning policy, and design changes. If a run fails,
report its command, exit status, diagnostic, and retained log path. Do not hide
errors, downgrade diagnostics, invent black boxes, change RTL, or retry with
weaker checks to obtain a successful run. Follow any explicit project recovery
procedure; otherwise leave resolution to the user/project.

## General scripting and synthesis

- If linter is specified, lint before synthesis until other linting policy is given directly.
- Inspect the existing synthesis entrypoint and configuration first. Preserve
  the selected frontend, target, source order, defines, parameters, and mapping
  constraints. Ask for missing target/library choices when they affect the
  requested deliverable; a generic experiment can proceed with its scope stated.
- Check `yosys -V`. Verify options with `yosys -h` and, for example,
  `yosys -p 'help synth'`. Use documentation matching the installed release;
  frontend and pass availability vary across builds and plugins.
- Use `.ys` files with `yosys -s flow.ys` for saved flows; use `yosys -p
  'command; command'` for short probes. `.ys` is Yosys command syntax, not Bash:
  shell variables, loops, and redirection do not work as shell syntax there.
  Use a shell generator or explicitly choose Tcl (`yosys -c flow.tcl`) when
  parameterized scripting needs it. Do not feed Tcl syntax to `-s`.
- Set a known working directory. Relative input, output, included-script, and
  memory initialization paths resolve from the process working directory, not
  automatically from the `.ys` file's directory.
- Quote paths for each language separately; shell quoting does not escape
  generated Yosys script text.
- List synthesis sources explicitly in dependency order, keeping simulation
  testbenches out. Preserve include directories (`-Ipath`) and defines
  (`-DNAME=value`) on `read_verilog`. Avoid broad globs that pick up generated
  netlists or change source order. Preserve memory data and other input files.
- For the built-in frontend, `read_verilog -sv` enables its supported
  SystemVerilog subset; it is not a promise of full language support. Keep the
  project's configured frontend/plugins. Ordinary `read_verilog` defines
  `SYNTHESIS` and `YOSYS`; `-formal` changes the mode and is not a synthesis fix.
- Elaborate an explicit top with `hierarchy -check -top top`. Apply top parameter
  overrides during elaboration, e.g. `hierarchy -check -top top -chparam WIDTH 16`.
  Load required library declarations before hierarchy checking. Declared black
  boxes must represent intentional project cells, not missing source files.
- Prefer the project's existing ASIC synthesis recipe. `synth -top top -noabc`
  prepares generic gates for explicit Liberty mapping; follow it with
  `dfflibmap` and `abc -liberty`. `prep` stops at a coarser representation and is
  not a replacement for full synthesis. Read
  [ASIC mapping](references/asic-mapping.md) when configuring the library flow.
- Keep pass order intentional: read inputs, elaborate, synthesize/map, check,
  report, export. The `synth` command already runs multiple passes;
  inspect its help before adding duplicate optimization or ABC calls.
  Use `-flatten` only when flattening is wanted. Use `select -clear` before
  whole-design synthesis, checks, reporting, and exports to reset both selection
  and active module scope.
- Use `check` for structural findings. `check -assert` makes those findings fail
  the run; the examples below deliberately use it. Preserve existing project
  check/warning policy. Synthesis and structural checks do not prove functional
  correctness or timing closure. `stat` reports resources at the current stage;
  generic cell counts do not establish physical area or timing.

## Reproducible ASIC project synthesis

For project builds, follow the user's layout, project `AGENTS.md`, and existing
build configuration for script, source, library, working, and output locations.
If something is not specified ask user and document choice.

Extend the project's build system when one exists. Otherwise copy
[assets/run-yosys.sh](assets/run-yosys.sh) and
[assets/synth.ys](assets/synth.ys) to locations selected for the project; the files
may live in separate directories. Fill the `.ys` template's `@LIBERTY_FILE@`,
`@SOURCE_FILE@`, and `@TOP@` editing placeholders, expand its ordered source list,
and configure its options. Placeholders are not Yosys variables and the launcher
does not substitute them. Quote inserted paths in Yosys syntax. The templates
require Bash, standard Unix utilities, Yosys, ABC, and the configured Liberty
file. They do not choose or download a library.

Configure the launcher's path defaults near its beginning, or supply them as
arguments. For example, fill these shell variables with the selected paths:

```bash
launcher="/chosen/location/run-yosys.sh"
work_dir="/chosen/synthesis/working-directory"
flow_file="/chosen/configuration/design.ys"
output_dir="/chosen/artifacts"
bash "$launcher" "$work_dir" "$flow_file" "$output_dir"
```

`work_dir` must exist. Absolute arguments work from any caller directory;
a relative `work_dir` resolves from the caller, while relative `flow_file` and
`output_dir` resolve from `work_dir`. Inputs and nested scripts inside the `.ys`
file also resolve from `work_dir`. The launcher creates the output directory.
Its `.ys` generator supports spaces in output paths; it reports an error for
output paths containing double quotes, backslashes, or line breaks.

If no paths are configured or passed, the launcher's defaults are its own
directory as the working directory, a companion `synth.ys`, and `yosys-runs/`
under that working directory for outputs. These are fallback locations, not a
required project layout; no project root is inferred from the launcher location.

The launcher creates a fresh `run.*` subdirectory under the selected output
directory to keep runs separate. Adapt that artifact convention if the project
defines another one. It saves the effective `.ys` script, working
directory, invocation, Yosys version, full console log, statistics, and netlists.
It propagates failures through `tee` and only creates `SUCCESS` after synthesis
and output checks finish. Failed runs retain their logs and partial artifacts.
Keep this output directory out of version control. The template's `synth.ys`
contains input and transformation commands; the launcher appends checks/reports
and output commands. The configured flow reports Liberty-based area in the
console log; `stats.txt` contains final mapped cell counts. Adapt the tail for
a downstream tool needing different exports.

Make reproduction inputs explicit in the checked-in configuration:

- Top, ordered sources, includes, defines, elaboration parameters, frontend and
  plugin loading, synthesis options, and output format.
- Exact Liberty libraries and process/voltage/temperature corner, technology maps,
  ABC scripts and constraints, and intentional black boxes.
- Pinned toolchain release/build or container digest covering Yosys, ABC, plugins,
  and Yosys share files. A version printed in a log records a tool but does not
  pin the next run to that tool. Document required environment setup.
- Source revision and dependency revisions. For dirty or untracked inputs,
  preserve a snapshot/patch with the run. Record hashes of external libraries,
  constraints, includes, memory data, and generated inputs; retain the actual
  files or an immutable way to retrieve them. The launcher does not snapshot
  these inputs automatically.

Avoid implicit caller environment overrides. If arguments or environment
variables are needed, validate and document them, then save their effective
values alongside the script. For generated scripts, quote/escape paths in Yosys
syntax as well as shell syntax. Replay using the recorded working directory and
same inputs/toolchain. Compare equivalent netlists/reports; log timestamps,
temporary paths, and runtime statistics need not be byte-identical.

## Standalone temporary synthesis

The agent chooses working, script, input, and output locations to fit the test
configuration, independently of the project-build layout. Apply directory
constraints only when user or project instructions explicitly cover standalone
tests. Locations may be separate directories. Preserve the working directory
needed by input data or use explicit absolute paths.

Use the same configurable launcher and a filled copy of the ASIC flow template,
or generate a direct `.ys` script with the needed checks/reports/exports. For
example, after creating the flow file in the selected location:

```bash
(
  set -euo pipefail
  launcher="/chosen/location/run-yosys.sh"
  work_dir="/chosen/test/working-directory"
  flow_file="/chosen/test/configuration/experiment.ys"
  output_dir="/chosen/test/results"
  bash "$launcher" "$work_dir" "$flow_file" "$output_dir"
)
```

If the test needs disposable storage and no location is specified, `mktemp -d`
is one way to allocate it. Keep run artifacts separate from inputs and other
variants, whether the selected storage is temporary or persistent.

For a structural idea check without a selected library, omit the Liberty read
and mapping commands, use `synth -top <top> -noabc`, `check -assert`, and plain
`stat`, and remove `-mapped` from the adapted launcher's final check. Label this
as a generic check before technology mapping; it cannot
establish ASIC cell area or mapped timing. Do not substitute it for a requested
ASIC build that is missing its library configuration.

Retain the script and log until the result has been reported. When comparing
ideas, use the same top interface, parameters, target, libraries, and toolchain;
keep each variant's artifacts separate. Inspect whether outputs remain connected
and whether optimization removed the logic under study before interpreting cell
counts. If a project supplies a runtime/resource limit, apply it and report a
timeout as incomplete synthesis.

## Report the result

State the synthesis stage/target, top and relevant parameters, command, tool
version, exit result, and artifact paths. Summarize useful statistics with their
scope. Surface warnings and failures without implementing a new error policy.
Never present partial artifacts from a failed run as a completed build.

## Official references

- [Yosys manual](https://yosyshq.readthedocs.io/projects/yosys/): select the
  installed version for command reference and scripting guidance.
- [Yosys source and synthesis examples](https://github.com/YosysHQ/yosys):
  inspect the tag/commit matching the installed build when documentation differs.
