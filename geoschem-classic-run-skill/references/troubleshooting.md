# GEOS-Chem Classic troubleshooting reference

Use this reference for GEOS-Chem Classic setup, build, run and job errors in any language. It contains generic procedures only: all `<...>` values are runtime placeholders. Answer and questions follow the user's current language. Collect evidence before proposing a change; changing old runs/shared source, deleting files or submitting another job needs the relevant authorization.

## 1. Locate the failing step

This file is **diagnostic reference only**, not a step entry file. Read it with `read` (use `offset`/`limit` for the relevant section) only after a concrete error inside the current step. Do not read it during initialization or use it to start later steps.

The six diagnostic checks below are **not** an alternative execution order. The GEOS-Chem user workflow follows: 1 connect → 2 confirm workspace → 3 find GEOS-Chem → 4 modify source → 5 compile → 6 configure → 7 submit → 8 check job. Diagnose the relevant numbered step and report the failing step; don't skip ahead to edits/compilation/submission to investigate. Before acting, also read the current step file (`references/step-0N-*.md`) with `read` and obey its entry and completion gates.

1. **Authentication/connectivity**: on every fresh activation, ask login first, as one question. Present the workspace or directory creation choices only after this reply; if the user asks for another login method, follow up on lacking details separately. When they choose the JSON-profile handoff, inspect only that supplied copy, validate host/port/user and that the declared authentication fields are filled without displaying their values. Missing/invalid fields mean going back to the user; do not search local shells, keys or model files for a substitute. Reuse a freshly confirmed SSH connection within this activation for later stages; for a new host ask for independent fingerprint confirmation before any opt-in. Never bypass an unconfirmed host-key fingerprint.
2. **Remote scope and directory permission**: after login is settled, ask the next unresolved item alone: the server working scope (accept absolute paths, relative paths, directory names, list indices or vague descriptions; resolve or match read-only on the server, then show the resolved full path for the user to confirm). Confirm only that workspace boundary in step 2; defer the `createRunDir` vs existing-rundir choice until after step 4's source-mechanism decision (do not run `createRunDir.sh` in step 3). On a fresh activation request only the first unresolved item and wait; don't combine these steps in a questionnaire or tool prompt, except voluntarily supplied complete answers may resolve several items. An explicit path for read-only inspection is not creation permission. Require fresh confirmation on each activation, never silent reuse of the previous host/profile/path or autonomous choice from `$HOME`/`pwd`. Connection success, default paths and previous read-only facts are not approvals. Every new folder requires explicit full-path permission before any side effect, including intermediate, sibling, temp or evidence packaging. Editing an existing directory is not permission to add missing subfolders; stop and show the resolved full path to ask for the user's confirmation of creation permission when needed. After scope and target are confirmed, verify named paths' permissions; resolving `CodeDir` and checking model data/config contents belongs to step 3 after reading its step file, not an implicit expansion of step 2. Never fall back to a locally discovered model. If a new local destination and explicit permission to create it were not supplied, ask those items sequentially; until then only perform read-only checks and don't create an archive directory.
3. **Configuration (step 6)**: find definitions/effective values for mechanism/met/grid/levels/start/end; compare the new files with reference only to identify differences; verify output directory and documented permissions.
4. **Compilation (step 5)**: CMake found the intended NetCDF/HDF5 and matching Fortran libraries; compiler/ABI, MPI and OpenMP correct; installed `gcclassic` exists and resolves runtime libraries.
5. **Scheduler (steps 7–8)**: distinguish PENDING, RUNNING, successful completion and failure from `squeue`, `sacct`, `.err`, `.out`, and main simulator log.
6. **Science execution during step 8**: find last exact simulated timestamp/subroutine/fatal message. Initial progress does not guarantee no downstream crash; diagnostics may not yet be due.

## 2. Workspace, run directory creation and source edits (steps 2–4)

- **Read menus; don't reuse option numbers.** Identify live mechanism/met/grid/levels labels. Wrong answers can still exit zero.
- **Missing Git** with explicitly untracked experiment is normally nonfatal. Check exit code, files and config.
- **Existing directory**: do not delete, recreate or select an alternative on your own. Report the path and confirm identity of this run; ask whether to use it or for a new target and explicit permission to create that full path. Do not create a workspace, build, logs, diagnostic output, archive, temp or staging folder implicitly, including through a helper. Automatic rerouting to another location is also prohibited. If the chosen parent or a required nested output location does not exist, pause and ask for that folder's creation permission; operating within an existing work area does not authorize making subfolders.
- **Permissions**: don't chmod 777 or change a parent's permissions just to bypass. Report inaccessible path and ask for permitted parent/source.
- **Shared `CodeDir` symlink**: builds may write generated source into it. If the original must stay unchanged, verify baseline and, with consent where needed, choose a run-local code copy and isolate the new link before building. Do not silently mutate shared code.

## 3. Compilation dependency mismatch (step 5)

Symptom: intended Fortran compiler, unexpected `Found NetCDF:` (e.g. a Conda path), stale missing dependencies, or mismatched shared libraries at launch.

1. Read real reference `CMakeCache.txt` for `CMAKE_PREFIX_PATH`, compiler, NetCDF/HDF5 libraries, MPI/OpenMP; inspect loaded environment and installed library locations. Don't substitute a uniform path from other systems.
2. Configure the new build explicitly; quote a semicolon-separated list as one argument:

   ```bash
   cmake ../CodeDir -DRUNDIR=.. -DMECH=<MECH> \
     -DCMAKE_PREFIX_PATH="<NETCDF_PREFIX>;<HDF5_PREFIX>"
   ```

3. Verify effective cache entries and configure output; also confirm the libraries exist for correct architecture and link/ABI.
4. For a genuinely stale new-run cache, ensure resolved target is this experiment's build only, no writer active, authorized cleanup scope, not `/`, real source or old build. Clean only that cache/dir if permitted and reconfigure; never global cache or reference build. Do not blindly duplicate a running make.
5. Check `make -j<jobs>` and `make install` statuses separately. Reduce concurrency if allocation/killed or memory limited; first verify previous job is dead. Complete compilation/install logs in the new run.
6. Inspect `test -x "$RUN_DIR/gcclassic"` and `ldd "$RUN_DIR/gcclassic" | grep 'not found' || true`. No `not found` and executable succeeds; empty `ldd` for static executable is not automatic failure. Don't launch a full model directly outside scheduler as a diagnostic test.

## 4. Initial restart time and metadata (step 6 configuration, verified during step 8)

- Read `HEMCO_Config.rc` restart entries and expected dates/filename patterns before inspecting matching files in input restart dir. Check variables, readability, dimensions and netCDF time.
- Filename can say the new date while internal `time:units` still points to the original reference origin. Renaming alone does not recalibrate the state. Read `time` value plus `units` and `calendar`, not only filename.
- Only on an authorized new copy, change `time:units` as needed to align the intended initial time; inspect attribute and arrays before/after. Do not change an original old run or source; verify raw arrays unchanged except deliberate metadata. Save baseline hashes and readback as change evidence.
- Actual log messages could be missing file, future time, time mismatch, or wrong restart. Check computed HEMCO path, start date, units and selected initial restart. Don't repeatedly resubmit to discover the problem.

## 5. Custom Hg diagnostics can fault in DEPVEL / drydep

Evidence: job fails soon after start, stderr SIGSEGV/forrtl with `drydep_mod_mp_depvel_` → `DEPVEL` → `DO_DRYDEP`; null-pointer store in diagnostics (`movss %xmm1,(%rbx,%rsi,1)` is one example). Log may progress a few hours.

Cause to test: custom `drydep_mod.F90` unconditionally writes `State_Diag%DryDepVellu1`…`DryDepVellu20`. A HISTORY setup that doesn't enable those fields may not allocate their buffers, causing null stores. Verify both source and **active `DryDep.fields`**, not commented examples or unrelated HISTORY collection. Source may use names such as `DryDepVellu1_Hg0`…`DryDepVellu20_Hg0` (20 in the known custom Hg case); verify exact registered suffix and cases from the live source/reference. No evidence that this happens for every Hg build.

On a new run, the minimal repair is enable all referenced fields in the correct HISTORY collection and read back names/count/placement. Don't delete source writes or modify a reference to work around; don't silently disable requested diagnostics. Report the fault and evidence, ask permission for the edit, then new submission if authorized. Preserve previous unsuccessful logs and trace the approved edit in the log.

## 6. Periodic Restart output scheduling

This is separate from restart **input** time calibration. Ask the user for checkpoint write interval; recommend annual (1 year) default but do not decide an unanswered question. The template `'End'` only writes at simulation end, not yearly. These apply to the HISTORY `Restart` collection, `.frequency` and `.duration` (not the `Restart` input path or other diagnostic frequencies).

For a supported interval, set both frequency/duration according to the installed version. Example conventions: six-digit `HHMMSS` (six hours = `060000`); operator `YYYYMMDD hhmmss` may have symbolic fields (`00000100 000000` for one year under GEOS-Chem Classic's documented year operator); daily includes an f8 day field, e.g. `00000001 000000`; month uses month part, not the year example. Look up the installed `History_ReadCollectionData` and time-string conversion before applying a custom period. **The printed syntax alone does not prove natural-month/year semantics**: don't guess `00000600 000000` for six months. Ask if unsupported/unclear.

Check startup readback of `Restart` frequency/duration; the default paired `'End'` is not equivalent to a nonzero interval. `No diagnostic output will be created for collection: "Restart"` with an interval longer than run calls for explaining/choosing a valid shorter interval or only-at-end. Metadata mismatch can stem from incompatible frequency/duration or duration of run. Do not silently override the user's choice; don't change instantaneous Restart to time-averaged. An output file at the initial timestamp alone is not proof of periodic production; verify later checkpoint or runtime logs after interval. Source/behavior can vary across versions; inspect actual release.

## 7. Slurm submit, status and resources

- **Submission proof**: numeric ID from `sbatch --parsable`. If call timed out, do not repeat `sbatch`: check current user's queue/recent jobs and matching directory for an already-created job; verify before using ID or reporting uncertainty. Avoid double resource consumption.
- **Verification schedule**: anchor timing immediately after the confirmed scheduler submission. The first check at **5 seconds** looks for confirmed errors and immediate failed exits; report any detected problem right away without waiting for the second check. Empty stderr or absence of a fatal message this early is not a successful runtime assessment. If no confirmed error, wait until **30 seconds** for startup/runtime errors and progress; report runtime problems as found. If it has started running, derive an ETA in the user's language only from two progress observations (simulated Δt/observed wall Δt), include remaining simulated time, measured startup overhead if applicable and use a clearly labeled estimate or range if uncertain. PENDING does not have a reliable ETA without additional scheduling evidence; RUNNING alone is not enough. A completed run gets actual completion evidence. Never replay `sbatch` when uncertain.
- **PENDING**: queue is not completed; `%R` explains constraints. Don't change resources/partition on your own. At 5 s this is not a runtime failure; follow the two-stage check to see whether a later startup fails.
- **RUNNING**: verify resources/job name/node, live log date advancing across distinct UTC observations and fatal stderr; periodic job may run long. Report running and the evidence-based ETA/uncertainty or explicitly unavailable if insufficient data. If run eventually succeeds and local evidence must be archived, verify successful completion in step 8, then use the post-success archive procedure; while RUNNING or failed, don't promise final success log.
- **COMPLETED**: verify exit `0:0`, normal termination, requested outputs. Some log output can be buffered or an output file is not due until first requested sampling interval; do not mistake that alone for failure or claim unfinished data already verified. Once verified, create **local** evidence package, don't rerun for logging, and ask the user to confirm.
- **FAILED/CANCELLED/TIMEOUT**: inspect `sacct -X`, signal/exit, `.err`, main log fatal markers, exact simulated date, and logs for the correct ID in the correct job directory. Keep unsuccessful evidence; an authorized fresh attempt is separate.
- **Resources**: inspect live `sinfo`, `scontrol show partition/node/job`, association/account limits and reference script. Generic FreeMem may not denote usable job memory; don't invent `--mem` where reference left it unset/approvable.
- **Launch**: OpenMP-only reference directly runs `./gcclassic`; don't add mpirun without evidence. Check documented compiler thread variables and actual CPU allocation. `--ntasks-per-node` does not automatically fix OMP threads. `--chdir` must point to the new run; if no account record yet, use queue, stderr and log evidence.

## 8. Stop point and report a failure

In the user's language report exact job ID/name, state and allocation, stderr/backtrace/last simulated date, confirmed root cause versus unproven hypothesis, smallest fix to which new-run file(s)/whether build cleanup or resubmission needed, and what authorization you need. Don't broaden into old experiments, shared source, global installs, deleting records or new submissions without appropriate permission.
