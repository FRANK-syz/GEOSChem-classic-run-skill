---
name: geoschem-classic-run-skill
description: "On-demand, language-independent activation for GEOS-Chem / GEOS-Chem Classic simulation runs in any language, including English, Chinese, mixed-language messages and requests carried over from earlier turns. Load only when the user wants to set up, run, rerun, configure, compile, submit, monitor, reproduce or troubleshoot a GEOS-Chem / GEOS-Chem Classic simulation: e.g. “run a GEOS-Chem simulation”, “set up a new GEOS-Chem run”, “reproduce the previous run with a new job name”, “change the Hg run Restart interval”, “why did gcclassic crash?”, “check my simulation job”, “运行 GEOS-Chem 模拟”, “新建实验”, “沿用刚才设置再跑一次”. Also applies when earlier context identifies the model and the user says only “run it again”, “change the job name”, “check the run”, or “save a local change log after it succeeds”. Domain files or tools such as geoschem_config.yml, HISTORY.rc, HEMCO_Config.rc, GCClassic, gcclassic may identify a run request, but filenames or historical mentions alone do not activate this skill. Do NOT load for literature or algorithm discussion, unrelated code development, ordinary SSH/Paramiko/CMake/Slurm/NetCDF work, skill maintenance, or generic requests merely mentioning a previous simulation. Use the language of the user's current request; keep answers, questions, logs and confirmation prompts in that language."
metadata:
  activation: "topic-gated by the model; not a hard keyword hook or translation layer"
  topic: "GEOS-Chem simulation run lifecycle"
  language: "user-language, including English and Chinese; language-independent triggers"
---

# GEOS-Chem Classic remote run workflow

## When to load

Use this skill when the request concerns **setting up, running, rerunning, configuring, compiling, submitting, monitoring, reproducing or troubleshooting a GEOS-Chem / GEOS-Chem Classic simulation**. Apply that condition semantically in English, Chinese, mixed-language chat or any other user language. Examples are “run GEOS-Chem using the previous settings”, “create a new run directory with job name …”, “change the Restart interval”, “why did my gcclassic job crash?” and corresponding Chinese requests. With earlier context identifying the model and job, short follow-ups such as “run it again”, “change the job name”, “check the run” or “save the edit log after it finishes” are relevant too.

Do not require the software name or fixed Chinese keywords in a follow-up when the target is unambiguous from the conversation. Do not load for literature, algorithms, unrelated source reading/development, generic SSH/Paramiko/CMake/NetCDF/Slurm administration, skill maintenance, or a historical mention alone. No SSH session, server-side hooks or external tools are needed just to match the topic.

Match requests to this workflow in their original language rather than assuming an English version of the skill exists. **Reply, ask questions and expose generated logs/confirmation in the user's current language** (English for an English request; Chinese for a Chinese request); honor an explicitly requested other language. Retain original variable names, filenames, values and quoted messages. This is model-side language matching, not an automatic translation engine or a guarantee of multilingual encoding support. If the request names GCHP or another non-Classic model, check applicability before applying Classic commands and restart mechanics.

This workflow turns a **new, isolated GEOS-Chem Classic simulation** from SSH login and discovery through directory creation, configuration, compilation, Slurm submission and verification into an auditable run. After a verified successful run, retain the complete parameter/change evidence in a **local modification log** and ask for user confirmation. Skills contain placeholders, never host credentials, personal absolute paths, actual node names or previous task job settings.

Build the append-only **local** record of original values, intended changes, operation source and explanations after reading baseline templates; do not put credentials, half-finished runtime configurations, full source copies or personal paths into the skill. A later adopted run may be recorded from the point it is actually observed: label the coverage and unknown history, never invent a baseline. The final log described below contains all parameters and actual corresponding source/rundir content, not only a summary.

## Hard constraints

1. **Privacy**: credentials stay in the memory/process environment of this task; never copy them into skills, run files, logs, examples or answers. Avoid command-line secrets; prefer SSH keys, otherwise interactive `getpass` or short-lived environment variables. Secrets in transcript or archived files must be redacted from evidence.
2. **Discover at runtime**: user inputs or live server inspection supply paths, libraries, partition, nodes and resources. Never reuse facts from an old transcript or the skill as site defaults. Ask when unable to identify them safely.
3. **Preserve existing assets**: read before writing. Create only the requested new run. Never change the reference run, old source/build/output or a new directory/script that already exists without specific consent for that object. `CodeDir` may point to shared source affected by generated files: identify this and confirm isolation with the user if original code must stay unchanged. Authorized changes to a new run are not permission to overwrite a baseline.
4. **Stop on actual blockers**: missing login/data/required settings, ambiguous scientific choices, incompatible compilers/MPI, real job/build errors and destructive operations need evidence and a question. Missing Git for an explicitly untracked template is usually nonblocking if the directory and configuration are valid.
5. **Do not repeat side effects**: allow adequate tool time for compile/edit/submit. A timeout or dropped SSH connection may have completed an action; check the remote shell processes, files and scheduler before retrying. Submit **once**, especially after an unknown `sbatch` outcome.
6. **Report verified facts**: read back each phase. PENDING, RUNNING, directory creation or a few initial timestamps do not establish successful completion.
7. **Local log after success**: only after phase 6 shows the requested run completed normally (COMPLETED, exit code `0:0`, no fatal error, verified artifacts) write the final log and evidence to the user's local workspace under phase 7. Say the run is still active/awaiting confirmation when it is not successful. Already collecting change evidence locally does not lift this gate. Archive only; do not modify/replay the completed run. Explicitly ask the user to confirm.

## Phase 0 — gather requirements and decisions

Use already supplied requirements where available; discover safe facts instead of making the user find paths manually.

| Item | Where it comes from |
|---|---|
| SSH host, port, user, authentication | User in this task. Use key where possible; never display secrets. |
| New run name and parent | User. Discover the parent from a supplied path/workspace, then confirm the new target is absent. |
| Reference run | User, or targeted search around the supplied workspace to find configured experiments. Read it only. This is not authorization to edit it. |
| Mechanism, meteorology, resolution, vertical levels | User; for “same settings”, read current reference `geoschem_config.yml`. |
| Start/end date, spin-up/analysis periods | User or explicit inheritance from reference. Verify date format and whether end is exclusive. |
| Initial conditions/restart | Named input, or the reference run's initial Restart. Check filename, internal time and required variables. |
| Diagnostic collections | User or reference `HISTORY.rc`. Inspect custom code for required diagnostic fields. |
| Periodic Restart output | **Ask and wait for a choice.** Recommend **every year** as default; offer a custom interval. Ignore old `End` as an answer only when the user explicitly selected it for this run. |
| Job name, partition/node, nodes/tasks/CPUs, time, memory/constraints | User; for an inherited job, inspect the reference **as currently configured** and scheduler. Physical requests, OMP/MPI threads and Slurm tasks are not interchangeable. |
| Compiler, NetCDF/HDF5, MPI/OpenMP | Actual reference `CMakeCache.txt`, loaded environment modules, compiler/library discovery and executable linkage; confirm usable paths. |

For “same as before”, verify from the live reference and record only differences requested now. Confirm scientific choices you cannot infer. **Regardless of prior settings, ask the user which periodic Restart interval to use for this new simulation**; do not infer it from a default `End`, a general diagnostic frequency or another experiment.

Before writing run settings/submitting, ask a numbered question in the **user's language**. For English, e.g.:

```text
How often should this simulation write Restart files? These are checkpoints for
future continuation, not the initial Restart input interval.
1. Once per year (recommended default)
2. Custom interval — give the number and unit (hours, days, months or years),
   and say whether it should be at 00:00 UTC.

You can reply directly, e.g. “yearly” or “every 6 hours”.
```

Use the same options in Chinese for Chinese users. Absence of an answer is not permission to select the default. If using an explicit value only for a separate, reversible preparation and deferring the final setting, keep it pending rather than claiming it was chosen. If the user explicitly chooses **no periodic Restart; write only at the end**, record that specific override and do not call it the yearly default.

## Phase 1 — SSH access and read-only discovery

### Login

Use the user's SSH method or this Paramiko helper (runtime library prerequisites apply):

```bash
python <skill-dir>/scripts/ssh_exec.py --timeout 60 -- "pwd; id"
```

Connection settings come only from `GC_SSH_HOST`, `GC_SSH_USER`, `GC_SSH_PORT` (default 22), plus `GC_SSH_PASSWORD` or `GC_SSH_KEY`; see `--help`. Unknown host keys are rejected by default; explicitly set `GC_SSH_TRUST_NEW_HOST=1` for this run only after confirming the host fingerprint. Never write real values into settings or skill. Existing SSH/Paramiko clients are fine if privacy/trust and authorization checks are preserved. Diagnose authentication/fingerprint/network failure separately from GEOS-Chem configuration.

Start with read-only identity and resources: `id`, `pwd`, `$HOME`, `df -h`.

### Locate code, data, configs and scheduler

Search only the user-supplied roots/reference and nearby subdirectories, not unrestricted `/`:

```bash
find "$START_DIR" -maxdepth 4 \( -name createRunDir.sh -o -name geoschem_config.yml -o -name HISTORY.rc -o -name HEMCO_Config.rc \) -print
```

- Confirm Classic sources and the executable `run/GCClassic/createRunDir.sh` (or its symlink); check version and template generation.
- Read site GEOS-Chem data registration (e.g. `.geoschem/config` if present), `GC_DATA_ROOT` and whether files needed by mechanism/met/date/resolution are present, readable and have space. Do not infer availability from directory names alone.
- Find an existing successful `gcclassic` build, its `CMakeCache.txt`, toolchain loads and actual NetCDF/HDF5 library prefixes.

```bash
command -v sbatch sinfo squeue sacct scontrol
sinfo -h -o '%P|%t|%D|%C|%N'
squeue -h -u "$USER" -o '%i|%j|%P|%T|%M|%D|%C|%R'
```

Read partition/user constraints and the reference script. Lack of a scheduler, unclear available memory or missing MPI are questions, not licenses to invent settings. `FreeMem` from a generic `sinfo` summary is not by itself the usable allocation.

## Phase 2 — Create the isolated run

1. Check the exact absolute target and parent; target must not exist and must differ from baseline/source. Only create this target.
2. In the source directory found above, run `createRunDir.sh` interactively, reading each displayed prompt. **Do not blindly replay menu numbers** if they differ: map the actual label to the mechanism (e.g. Hg), meteorology (e.g. MERRA-2), grid (e.g. 2.0×2.5), levels (e.g. 47), existing parent directory, requested absent run name and Git tracking (`n` unless requested otherwise). Missing Git can warn and still succeed if untracked is allowed; verify exit code and files.
3. If a PTY is needed, read each prompt and wait; stop on unexpected/unknown prompt. Nonzero status is a real failure. Do not rerun creation over an existing path.
4. Inspect the template `geoschem_config.yml`, `HISTORY.rc`, `HEMCO_Config.rc`, input restart directory, output directory, `build` and `CodeDir` link. Resolve links so you know what is shared. Record the baseline before changing anything.

## Phase 3 — Configure the new experiment

Only edit the authorized new run. Read relevant blocks completely, apply minimal precise edits with readback (prefer a temporary file and atomic rename); re-read a file before editing it again if it may have changed. Do not alter a reference or global toolkit to make the new run work. If an authorized change changes later behavior, log that event rather than overwriting earlier values.

### 3.1 Main settings and emissions

Check `geoschem_config.yml` mechanism, dates, met, resolution, levels and data root. Typical key shape, **exact format depends on live schema/version**:

```yaml
simulation:
  name: <MECHANISM>
  start_date: [YYYYMMDD, 000000]
  end_date: [YYYYMMDD, 000000]
  met_field: <MET_FIELD>
  resolution: <RESOLUTION>
  num_levels: <LEVELS>
```

- For “through the end of year Y”, use the exclusive boundary `(Y+1)-01-01 00:00:00` and state it. Use structured YAML or strict anchored edits and verify these values are not accidentally changed in another section.
- When reproducing, compare the new values with the live reference; only desired differences should occur. Keep new absolute locations specific to this task, not hidden old identities in a generic template.
- Inspect HEMCO restart input flags/filename patterns/data root and check whether unchanged defaults fit the scientific request. Do not silently change mechanism/emissions to suppress an error.

### 3.2 Diagnostics (`HISTORY.rc`)

Check the appropriate active collections, e.g. Restart, SpeciesConc, MercuryEmis/DryDep/WetLossConv/WetLossLS as relevant. Validate `EXPID`, files/directories, sampling frequency, duration, mode and active collection flags. Include fields in the correct collection list, not other collections or comments. Preserve other diagnostics when changing Restart scheduling.

**Periodic Restart output (mandatory checkpoint).** Read the active collection named `Restart` and `.frequency`, `.duration`, `.mode`, `.fields`, `.filename`. The common template `'End'` for frequency and duration writes only at the simulation end: it does **not** mean yearly. Initial input reading happens in HEMCO and is separate from this output schedule. User's approved interval applies to both `.frequency` and `.duration` with the supported pairing; do not disable high-frequency Restart, change `instantaneous`, drop fields, or repurpose another diagnostic collection.

- For the **default yearly** option (if supported and the duration is sufficient), GEOS-Chem Classic commonly uses `00000100 000000` for each of `Restart.frequency` and `Restart.duration`; it is a **`YYYYMMDD hhmmss` style operator, not a literal date**. Monthly and daily operators differ (`00000100 000000` for month and `00000001 000000` for day in the documented convention). Verify from installed source before applying a nonstandard interval.
- **Custom** examples, only when supported/confirmed: every 6 hours `00000000 060000`, 7 days `00000007 000000`, 30 days `00000030 000000`, 2 years `00000200 000000`; do not guess natural-month/year operators (`00000600 000000` etc.) from the format alone. Inspect installed History utilities for time-string conversion, `DeltaYMD/DeltaHMS`, `FileWriteYmd/Hms`, `FileCloseYmd/Hms`, allowed equal/paired values, and whether an operator means months or years. Translate the user's chosen interval with that evidence; retain original values for audit. If the required period is ambiguous or unsupported, tell the user and ask for a feasible precise interval.
- Keep required punctuation/quotes consistent with the file, and don't edit only one of a paired frequency/duration. Check parsing log for the actual Frequency/Duration and `No diagnostic output will be created for collection: "Restart"`. An interval longer than the run cannot be advertised as producing a recurring checkpoint. For example, a 6-month run does not meet a “every 6 months” requirement (it needs at least that span to reach the first write); ask about accepting such an interval with a later first write or end-only output. Never choose for the user. Don't assume version 14.1.1 behavior is shared by every future release.
- Verify count/scheduling after crossing the first interval. The initial restart file already in the input directory is not a produced checkpoint; annual output is not monthly by default. Report the selected/effective period and actual observed files without mislabeling `'End'` as a bug when the user authorized it.

**Custom Hg diagnostics check.** Some custom `drydep_mod.F90` implementations unconditionally assign `State_Diag%DryDepVellu1`…`DryDepVellu20`. Their diagnostic buffers are allocated only when the HISTORY entries enable those diagnostics; missing entries can cause a `DEPVEL` SIGSEGV on null writes. For such code ensure the correct `DryDep.fields` contains all referenced cases. The previously encountered custom Hg suffix set is `DryDepVellu1_Hg0`…`DryDepVellu20_Hg0` (20 entries); confirm actual names/cases/allocation logic from the live source rather than extrapolating to another model. Keep missing custom diagnostics fix confined to the new run and record changes; don't suppress source writes or old run entries. After failure, report evidence and obtain authorization for edits/resubmission.

### 3.3 Initial Restart input and time calibration

Read HEMCO restart filename/extension/flag, check matching files and source/experiment identity. Cold starts must have appropriate initial conditions; continuation/hot starts need the valid prior state. **Changing a filename does not change NetCDF time metadata.**

- Inspect `time:units`, calendar, values, dimensions and required variables. Typical time units are `minutes since <reference date> UTC`; `time` is absolute relative to that origin. Confirm the model's first simulated date/time matches the intended state.
- If the user supplied a restart for a different reference date, preserve original bytes; copy only into the new run before changing that authorized copy's time origin with `ncatted` or structured NetCDF writer. Example only after inspecting attributes:

```bash
ncatted -a units,time,m,c,"minutes since YYYY-MM-DD HH:MM:SS UTC" "$NEW_RESTART_COPY"
ncdump -h "$NEW_RESTART_COPY" | sed -n '/time:units/p'
```

- Record original/source hash and calibrated hash; compare variable arrays to the source to verify data unchanged except the intended time metadata, check size/permissions. Log before/after values and reason. Do not alter the original reference Restart or reuse calibrated BASE as a new calibration.
- A missing/dropped restart, mismatched time or wrong starting date calls for inspection of HEMCO path, HISTORY Restart filename template, start date and units, not blind resubmission.

## Phase 4 — Build and install

Use the new run's independent `build` and verified environment. Read relevant `CMakeCache.txt`/loaded modules; ensure actual libraries match compiler/ABI and NetCDF-Fortran/HDF5 prerequisites. Stale caches can bind an unintended Conda NetCDF even when the requested prefix was supplied. Confirm `Found NetCDF:` in configure output and cache paths; do not stop at “configuration succeeded”.

Typical command for this workflow's GEOS-Chem 14.1.1 environment after discovering exact values (not site defaults):

```bash
cd "$RUN_DIR/build"
cmake ../CodeDir -DRUNDIR=.. -DMECH=<MECH> \
  -DCMAKE_PREFIX_PATH="<NETCDF_PREFIX>;<HDF5_PREFIX>"
make -j<jobs>
make install
```

Verify real compiler/options/MPI-OpenMP configuration from the live cache/reference; match requested mechanism and new `RUNDIR`. Check fresh build state/messages, **each** command's exit status and last errors, save logs in the new build. A tool timeout or disconnect is not proof of termination; inspect running processes before retrying. Only clean a proven newly created run's own build and only within authorized cleanup scope. Never clean source/reference/root or alter unrelated caches. If needed ask for missing libraries/compiler; never install globally without consent.

Check installed `gcclassic` is executable and linked; `ldd ./gcclassic` has no `not found` (no output for a static binary is not a failure). Confirm relevant cache/build metadata. Never run the full scientific simulation interactively outside the scheduler as a build test.

## Phase 5 — Write and validate the Slurm script

Use the requested job name/resources or the current verified reference settings, and live scheduler names. The optional [Slurm skeleton](templates/slurm.sh.tmpl) is parameterized; copy into the new run and fill values, do not overwrite an existing script. Direct launch example:

```bash
#SBATCH --job-name=<JOB_NAME>
#SBATCH --nodes=<NODES>
#SBATCH --ntasks-per-node=<TASKS_PER_NODE>
#SBATCH --partition=<PARTITION>
#SBATCH --chdir=<NEW_RUN_DIR>
#SBATCH --error=%j.err
#SBATCH --output=%j.out
#SBATCH --time=<HH:MM:SS>
#SBATCH --no-requeue
ulimit -s unlimited
time ./gcclassic > ./log
```

Omit/comment unsupported or unrequested memory/node pinning unless confirmed; never invent memory. Bind job cwd with `--chdir` or verified equivalent so inputs resolve from the new run. If reference runs `./gcclassic` directly, do not spontaneously add `mpirun`; add it only when build/site requires. Verify whether OMP threads must be explicit, actual CPU use, and Slurm task counts. Check syntax/read back directives and paths, appropriate file permissions, available partition/queue. No extra miscellaneous scripts needed when only running the model.

## Phase 6 — Submit once and check after 30 seconds

Only after authorization to submit:

```bash
cd "$NEW_RUN_DIR"
sbatch --parsable slurm.sh
```

Capture the job ID (strip `;cluster` on `ID;cluster`). A returned number is evidence of queued submission, not completion. If timeout makes outcome uncertain, **do not submit again**: inspect scheduler for that job and process, current queue by user, job files, then reuse confirmed ID or tell user what is uncertain.

`time.sleep(30)` before a first status check, using a tool timeout sufficient for the whole operation. If the calling tool times out mid-submit it may keep executing remotely; inspect actual state rather than replaying.

```bash
squeue -h -j "$ID" -o '%i|%u|%j|%P|%T|%M|%D|%C|%R|%S|%E'
sacct -X -j "$ID" -n -o JobID,JobName,Partition,State,ExitCode,Elapsed,Start,End,NodeList
cd "$NEW_RUN_DIR"
ls -l --time-style=long-iso "$ID.err" "$ID.out" log
wc -c "$ID.err" "$ID.out"
tail -n 25 "$ID.err"
tail -n 25 log
grep -a -- '---> DATE:' log | tail -n 3
```

Interpret literally in `squeue`/`sacct`:

- **PENDING** — not running yet; report reason/resource constraints, don't say completed or silently change resources/resubmit.
- **RUNNING** — report allocation and current date, verify no fatal stderr, confirm progress across checks. It is not final success; notify that post-success logging is pending.
- **COMPLETED** — inspect scheduler state/exit code, clean/no fatal stderr, actual normal ending and artifacts before calling success. Post-success log work follows. Buffered stdout or output not due yet is not automatically a crash; check requested frequency/time.
- **FAILED/CANCELLED/TIMEOUT or nonzero exit** (may appear as `46:0` or `11:0`) — check `sacct`, `.err` backtrace (`SIGSEGV`, `forrtl` etc.), main log and flags (`FATAL`, `error termination`) and last timestamps. Report evidence and options, ask before edits/new submission. Preserve prior evidence; an authorized fix is a separate change/try with a new job ID.

## Phase 7 — Post-success local modification log and user confirmation

### 7.1 Timing and local destination

Write the final run log and evidence only after the requested run passes the success checks above. Never resubmit or continue the simulation just to create/collect this log. An ongoing or failed run is not “successfully archived with the final record”. On a language-neutral successful retrieval, communications still use the user's language.

**Local** means the user's machine/workspace that initiated this task, not automatically the SSH host. Default to a new dedicated directory in the current workspace named for the run/job to avoid collisions (for example `<task-workspace>/modification-logs/<run-id>/` is only a naming pattern). Use a user-specified destination/overwrite scope if authorized; inspect first and ask before replacing existing artifacts. Never include passwords, secret-bearing configuration/auth environments, `.ssh` or personal keys. Keep all scientific/numerical/runtime parameters (including actual paths as requested evidence), except only credential fields. Missing Git does not waive this archive.

### 7.2 Complete parameter and change records

Suggested package, names may vary, required meaning may not:

```text
modification-log.md              human-readable timeline, decisions, tables, limits
parameters.tsv                   effective/default/discovered/revised values
parameter-changes.diff           accurate baseline text patch where applicable
changes.tsv                      append-only UID, UTC time, scope, lines, hash, cause
artifacts-manifest.tsv           logical origin, archived relative path, hashes
evidence-original/               applicable baseline config/source/attribute content
evidence-final/                  complete final corresponding content
checksums.sha256                 local archive integrity
```

Write the human-readable log in **the user's current language** (not hardcoded Chinese); keep parsed keys and code excerpts verbatim. Include job ID and completion evidence, chronological operations and authorizations, for each real modification old→new content and rationale, final parameters, hashes and evidence links, coverage and any unknowns.

`parameters.tsv` with tabs, at minimum `parameter`, `scope`, `source_or_value`, `final_value`, `basis`, `status`; cover:

- mechanism/met/grid/resolution/vertical levels/dates/data root/emissions and HEMCO read switches;
- initial Restart input + copies, calibrated metadata before/after, time coordinate, variables/dims, values unchanged validation;
- explicit periodic Restart settings `.frequency`/`.duration`, original `'End'` or operator, interpretation, user's decision; distinguish from input restart;
- enabled diagnostics, DryDep additions/count/name, sampling/output paths/duration/mode and EXPID;
- actual compiler/toolchain and library prefixes, build macros/flags, installed executable and attributes; allocation, job name/partition/node/tasks/CPUs/threads/walltime/workdir, actual launcher, log/error destinations and runtime status;
- actual default/inherited, requested, observed and revised values, never conflating default with effective. Read back startup settings and cite where configured elsewhere (environment/version) rather than guessing. Credential-free scientific and configuration evidence stays intact.

`changes.tsv` and the timeline identify only observed edits, their scope (source/rundir/nested build config/scheduler/input data attributes), file, line/symbol, before/after, actor authorization, result and evidence reference. Reconstructing evidence is not “another edit”. Where nothing in source changed, say zero content edits and keep snapshot/hash; don't manufacture an edit or a throwaway patch. Baseline template may be custom upstream source: distinguish inherited content from changes during this task. For binary `ncatted` time attribute changes, log NetCDF attribute/time readback and data equality; literal textual diff may not apply. Preserve intermediate edits as append-only events; final copy handles effective state, the log traces changes. Never assert an unverified original baseline or claim that another run's altered setting was inherited.

### 7.3 Source and run-directory content: final, baseline and provenance

After successful run verified and target chosen, **read-only** collect what the model actually used. Start from installed run `CodeDir` (resolve symlink, actual target and version/commit; identify whether shared), and actual `cwd`/rundir mapping. Use earlier read-only baseline snapshots + source code control/imported archive where available. Do not freeze by editing linked shared code after the run, warming caches or rerunning; pin baseline before execution and note actual referenced readiness. Copying via SFTP to local does not modify the run.

`artifacts-manifest.tsv` must map for each retained item: type (source/rundir/build-config/scheduler), original location, local relative path, symlink→target if any, inclusion rationale, content-change marker, bytes, SHA-256, timestamp/baseline reference and job ID. `checksums.sha256` verifies local files against final source bytes/calculated hashes (local-only verification does not require re-reading every file remotely if the same archive was read). Distinguish complete file content from metadata-only entries.

1. **GEOS-Chem source**: inspect and archive actual participating `CodeDir` code such as `Interfaces/GCClassic`, `GeosCore`, `HCM`/HCO interface, `History`, `GeosUtil`, `KPP` (as used by this mechanism), modified files plus relevant build/interface code in full before/after where available. **Do not archive only a diff**: every actual edit is contextualized by full original/final files. Unchanged model source entries carry file paths and baseline hashes; where full reviewable proof is required fetch unmodified effective source according to a list and explicitly exclude `.git`, object files, big binaries or unrelated docs so coverage is honest. Do not mistake this generic skill or a similar old source tree for the code actually used in the experiment. Build-time generated .F90/interface writes are source-generated/build-config entries where relevant.
2. **rundir/config**: archive complete effective content of `geoschem_config.yml`, `HISTORY.rc`, `HEMCO_Config.rc`, used custom settings/parameter inputs, run/slurm scripts, environment/compiler settings if applied and actual entry-point targets. Preserve full text, not only selected values. For initial Restart NetCDF, record complete relevant `ncdump` attribute original/final, time/axis verification and hashes/sizes, avoiding a huge redundant binary unless user explicitly asks within their storage budget. Binary/data outputs generally not uploaded; they are evidence of run outcome as needed. Keep all configuration parameters, no credential secrets.
3. **nested/generated build details**: record CMake/make-generated configuration, generated KPP/interface source actually changed over baseline, or define selective exclusions. Record bulk compiled object/library counts, paths, versions, directory/hash summaries and selection rules where individual text copies are inappropriate. Effective compiled code is identified by build image/cache/reference hash. Make coverage limits explicit rather than claiming “full source/binary backup”.
4. **Baseline/proof**: an available observed pre-edit file is the original; validated base version/archived template can supply upstream baseline when actually applicable. Never infer an old file's bytes from final content. If original is unavailable report a known gap and supply available line diff/context. Compare with a reference only as evidence, not automatic proof that the current session changed all differences.

### 7.4 Local write, validation, and explicit confirmation

Use SFTP or similar **read-only on source** when the local tool cannot read remote files; do not create a writable remote replica simply to stage logs. Do not chmod/chown the run or touch files for read permission. If read permission blocks an item, name the gap rather than bypassing. Do not re-upload to the finished run.

Persist UTF-8 in new local paths without overwriting; read back markdown/TSV and verify hashes. Windows legacy encoding can corrupt user-language logs. Check every change has corresponding evidence; original/final content opens and matches the manifest; no secrets; summarize omitted bulk files/extraction scope and any missing baseline. In the user's language, provide local log link, outcome, final key settings and limits (including no source changes if true), then ask them to inspect and **confirm** the parameters and edits.

For English request, use e.g.:

> The simulation finished successfully. I saved the source, rundir files, effective parameters and modification evidence to the local change log: [change log](<log-link>). Please inspect it and confirm whether the modifications and final parameters match what you intended. If anything differs, tell me what to correct; I have not changed or rerun the completed simulation.

For Chinese requests, use the equivalent clear Chinese confirmation sentence, linking the local log. If the simulation is not yet verified complete or local archival is incomplete, say what exists (including earliest retained evidence) and what is pending; never ask for “successful log confirmation” when no successful log was delivered. A file link is not the user's confirmation; wait for their response before treating it as approved, and take direction before reverting or resubmitting.

### 7.5 Concise final report

Include new run path as this run's actual fact (never put it in generic skill templates), mechanism/met/grid/levels/dates, initial Restart provenance/time calibration, **selected and actually applied periodic Restart interval**, relevant diagnosis edits and CMake result; jobname/ID, allocation and requested vs observed status, last timestamp/output and time. While still RUNNING, explicitly state what remains to check. After success include local log link, validation/coverage and confirmation request in the user's language. Keep secrets out of all artifacts and messages.

See [troubleshooting reference](references/troubleshooting.md) for diagnosis. The [Slurm skeleton](templates/slurm.sh.tmpl) is optional.
