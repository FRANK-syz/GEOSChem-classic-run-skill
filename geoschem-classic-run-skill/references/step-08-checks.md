# Step 8/8 — 检查任务 (Check the task)

> 文件定位：本文件只服务第 8 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 7 步已确认作业 ID 并记录 `T0`；用户已要求开始检查/继续，或在本轮提交前已明确要求“提交并检查”。

## 本步细则

本步从第 7 步记录的 `T0` 起算检查。绝不因为开始第 8 步或跨了对话轮次而重新执行 `sbatch`。后续持续监控都留在第 8 步，不开启独立的后台定时任务。

**Stage 1: fast check at 5 seconds after `T0`.** Wait `max(0, (T0 + 5 seconds) - current UTC)` only if that time is still in the future. This stage is an **error check**, not a long running-health assessment at 30 seconds. Generate the active run paths from the job's verified working directory (the submitted `--chdir` when confirmed); do not read a different run's `log` or `.err`.

Check the job's recorded exit info (`sacct -X`), queue entry if it is still present (`squeue`, with a state column that distinguishes an absent entry from a reported state), the verified Slurm stdout/stderr paths (`.out`/`.err` may be configured differently), and the simulator main log if it exists. Check the configured and mapped actual paths, not only default names. Read log contents as text; `grep -a` on an arbitrary log file could print binary noise. Logs may not be flushed at 5 seconds. Scheduler failures, missing executable/input, permission errors, restarts/rejections/requeue, nonzero/abnormal job exits, and clear Fortran/runtime fatal markers are problems to report now. Empty stderr immediately after submission or a pending job is **not** proof of success, but also not an error.

- **Confirmed error or job already terminated unsuccessfully:** immediately stop the monitoring sequence and report the problem to the user in plain language: exact job ID/state/exit code or signal, error excerpt, first affected stage and evidence source. If the cause is not proven, state the likely cause and what evidence is still needed. Do not wait another 30 seconds to report a known error, and do not edit/resubmit it. For a just-started failure, handle it like a failed job in the final report.
- **No confirmed error by the 5-second check:** do not early-claim that the job runs correctly or poll repeatedly. Proceed to Stage 2. **PENDING** at 5 seconds is not a runtime error; report queue state/reason and whether an ETA is possible, but still do scheduled monitoring only where it can expose an error. A pending job has no reliable runtime ETA derived from observed progress; if the site has historical start-time predictions, you may label an estimate and its uncertainty based on live queue/priorities, or say it cannot be reliably predicted.

**Stage 2: not earlier than 30 seconds after `T0`.** After a clean fast check, wait until at least the 30-second deadline (normally `max(0, T0 + 30 s - current UTC)`, because Stage 1 already consumed most of that period). If a scheduled status check fails because of a transient error or a lost connection, retry only the read-only check as needed, checking the existing scheduler ID/job files rather than submitting again. At this later point examine **runtime problems**: job state/exit, current stderr/fatal or runtime message, actual startup/loading failure, progress in simulator UTC date and time, stalls/errors, output/write failures, missing restart/input and resource failures. A job that completed during the interval must be verified on completion rather than assumed healthy. Report new problems as soon as they are confirmed; don't pollute the check with unrelated historical failures.

Example checks: redact secrets before including any error excerpt; actual stdout may be in configured path rather than the defaults below.

```bash
date -u +%s
squeue -h -j "$ID" -o '%i|%u|%j|%P|%T|%M|%D|%C|%R|%S|%E'
sacct -X -j "$ID" -n -o JobID,JobName,Partition,State,ExitCode,Elapsed,Start,End,NodeList
cd "$VERIFIED_JOB_WORKDIR"
ls -l --time-style=long-iso <ACTUAL_SLURM_STDOUT> <ACTUAL_SLURM_STDERR> <ACTUAL_MODEL_LOG>
wc -c <ACTUAL_SLURM_STDERR> <ACTUAL_SLURM_STDOUT>
tail -n 25 <ACTUAL_SLURM_STDERR>
tail -n 25 <ACTUAL_MODEL_LOG>
grep -a -- '---> DATE:' <ACTUAL_MODEL_LOG> | tail -n 3
```

Use sufficient tool timeout or separate calls for the fast/later stages; don't lose already scheduled timing or get blocked for 30 seconds when a clear failure is already observed. The wait is not proof the process stopped. If SSH dropped, it may still run: inspect first, never replay submission. Intermediate reporting language must be honest: at 5 seconds no detected errors means only the quick check passed; at 30 seconds RUNNING means it has begun progressing, not finished successfully. Delay local modification-log generation until verified normal completion (the post-success archive section in this file, after normal completion is verified).

Interpret literally in `squeue`/`sacct`:

- **PENDING** — not running yet; explain reason/constraints, don't say completed or silently change resources/resubmit.
- **RUNNING** — report allocation and current simulated time; verify no fatal errors, confirm progress across timing observations. Compute an ETA and tell user when both run start and progress evidence are available (below); otherwise report what is unknown. The local successful-run log remains pending.
- **COMPLETED** — verify scheduler state/exit `0:0`, no fatal stderr/runtime error, normal model ending and requested artifacts before calling success. Buffered stdout or an output not yet due is not automatically a crash; check requested frequency/time. Once attained, evaluate normal completion here in step 8, report the actual finish time (not an ETA), then proceed to the post-success local log procedure with authorized destination and creation.
- **FAILED/CANCELLED/TIMEOUT or nonzero exit** (may appear as `46:0` or `11:0`) — read `sacct`, `.err`/runtime stderr traceback (`SIGSEGV`, `forrtl` etc.), main log flags (`FATAL`, `error termination`) and last timestamps. Report evidence and options immediately; default no automatic edit or resubmission. Prior failure evidence must remain; authorized repair gets separate change/try records and new job ID.

**Estimate finish time only from observed progress, in the user's language.** “RUNNING” alone is insufficient. First tally/confirm remaining simulated time `R` from the start, configured exclusive end and actual last-completed simulated timestamp in the startup/runtime log. Be explicit about incomplete heartbeat intervals and planner wording; do not turn requested/config total into actual completed time. Use at least **two distinct simulated timestamps with distinct measured UTC observation times**, in a stable progress-producing stage; the short first check often has insufficient progress, so don't fabricate an ETA from scheduler “RUNNING” status. If two observations are not available yet, report that the ETA is currently unavailable and check at the next natural progress checkpoint. When the requested submission check is the 5-second and 30-second pair, the exact ETA can instead be given with the 30-second report (if dates advanced) or after another scheduled observation, not by delaying the required status report to accumulate timing data. Define removed startup overhead carefully by the observation anchor (e.g. progress advancing `d` simulated seconds per stable measured `dt` elapsed seconds between two UTC observations). Do not divide by CPU time/scheduler elapsed if measuring from an earlier job start with unmet startup overhead.

```text
Observed throughput = Δ simulated time / Δ observed wall time  (same units)
Remaining time ≈ R / observed throughput
Estimated finish (UTC) ≈ final observation UTC + measured overhead + R / observed throughput
```

Exclude queue wait and non-running gaps from the throughput interval; if job starts later, use its actual scheduling start and last completed date/time to expose startup overhead. For a running job, retained startup overhead up to the first progress observation already consumed part of total wall time: estimating from its last progress point adds remaining work; estimating from scheduling start includes a measured or reasonably bounded allowance for initialization/IO. Add any known, evidence-based systematic paused periods separately and do not blindly subtract a similar benchmark's speed as if it were this job. If only submission time is known and no separated queue start, don't give false precision. PENDING/inactive jobs may have resource/hold time; show its queue status rather than inventing a stable runtime. Save numeric source timestamps, measured elapsed, progress numerator/denominator and calculation basis for the final report.

Report the ETA as a **UTC timestamp plus user's local timezone where practical** (or the explicit UTC instant and unambiguous relative estimate), with a range when startup, heterogeneous load, a long pause, output bursts or few samples make it uncertain. State it is an estimate with observed speed, not a promised completion time. Very short samples have wider uncertainty, a stall or stalled progress invalidates extrapolation, and a clear error cancels/revises it. If the run is already complete use actual time; if PENDING unable to estimate clearly say why and next check. Do not fabricate minutes/seconds or silently assume nominal throughput from another experiment.

## 成功后的本地修改日志与确认（只在核实正常完成后）

Write the final run log and evidence only after the requested run passes the success checks above. Never resubmit or continue the simulation just to create/collect this log. An ongoing or failed run is not “successfully archived with the final record”. On a language-neutral successful retrieval, communications still use the user's language.

**Local** here has one narrow meaning: the final, post-success evidence archive on the user's machine that initiated this task. It is not execution of GEOS-Chem and is not selected by searching that machine for model files. Before writing the archive, show the proposed archive path and ask the user to confirm its destination and whether a new directory may be created; no search-placeholder workspace path is chosen automatically. Use the authorized destination without overwriting, create only the agreed new package, and redact any credential references. Never include passwords, private keys, profiles, auth-cache environments, `.ssh` or personal keys. Preserve scientific/numerical/runtime parameters (including actual remote paths as evidence). Missing Git does not waive this archive.

### 8.2 Complete parameter and change records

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

### 8.3 Source and run-directory content: final, baseline and provenance

After successful run verified and target chosen, **read-only** collect what the model actually used. Start from installed run `CodeDir` (resolve symlink, actual target and version/commit; identify whether shared), and actual `cwd`/rundir mapping. Use earlier read-only baseline snapshots + source code control/imported archive where available. Do not freeze by editing linked shared code after the run, warming caches or rerunning; pin baseline before execution and note actual referenced readiness. Copying via SFTP to local does not modify the run.

`artifacts-manifest.tsv` must map for each retained item: type (source/rundir/build-config/scheduler), original location, local relative path, symlink→target if any, inclusion rationale, content-change marker, bytes, SHA-256, timestamp/baseline reference and job ID. `checksums.sha256` verifies local files against final source bytes/calculated hashes (local-only verification does not require re-reading every file remotely if the same archive was read). Distinguish complete file content from metadata-only entries.

1. **GEOS-Chem source**: inspect and archive actual participating `CodeDir` code such as `Interfaces/GCClassic`, `GeosCore`, `HCM`/HCO interface, `History`, `GeosUtil`, `KPP` (as used by this mechanism), modified files plus relevant build/interface code in full before/after where available. **Do not archive only a diff**: every actual edit is contextualized by full original/final files. Unchanged model source entries carry file paths and baseline hashes; where full reviewable proof is required fetch unmodified effective source according to a list and explicitly exclude `.git`, object files, big binaries or unrelated docs so coverage is honest. Do not mistake this generic skill or a similar old source tree for the code actually used in the experiment. Build-time generated .F90/interface writes are source-generated/build-config entries where relevant.
2. **rundir/config**: archive complete effective content of `geoschem_config.yml`, `HISTORY.rc`, `HEMCO_Config.rc`, used custom settings/parameter inputs, run/slurm scripts, environment/compiler settings if applied and actual entry-point targets. Preserve full text, not only selected values. For initial Restart NetCDF, record complete relevant `ncdump` attribute original/final, time/axis verification and hashes/sizes, avoiding a huge redundant binary unless user explicitly asks within their storage budget. Binary/data outputs generally not uploaded; they are evidence of run outcome as needed. Keep all configuration parameters, no credential secrets.
3. **nested/generated build details**: record CMake/make-generated configuration, generated KPP/interface source actually changed over baseline, or define selective exclusions. Record bulk compiled object/library counts, paths, versions, directory/hash summaries and selection rules where individual text copies are inappropriate. Effective compiled code is identified by build image/cache/reference hash. Make coverage limits explicit rather than claiming “full source/binary backup”.
4. **Baseline/proof**: an available observed pre-edit file is the original; validated base version/archived template can supply upstream baseline when actually applicable. Never infer an old file's bytes from final content. If original is unavailable report a known gap and supply available line diff/context. Compare with a reference only as evidence, not automatic proof that the current session changed all differences.

### 8.4 Local write, validation, and explicit confirmation

Use SFTP or similar **read-only on source** when the local tool cannot read remote files; do not create a writable remote replica simply to stage logs. Do not chmod/chown the run or touch files for read permission. If read permission blocks an item, name the gap rather than bypassing. Do not re-upload to the finished run.

Obtain the required new-location permission for a fresh activation before creating **any** local output folder, including the post-success archive or its intermediates. If the user hasn't approved a local destination, finish read-only checks and ask for a destination/new-folder permission; do not create a missing directory as default. Persist UTF-8 in the user-approved paths; read back markdown/TSV and verify hashes. Windows legacy encoding can corrupt user-language logs. Check every change has corresponding evidence; original/final content opens and matches the manifest; no secrets; summarize omitted bulk files/extraction scope and any missing baseline. In the user's language, provide local log link, outcome, final key settings and limits (including no source changes if true), then ask them to inspect and **confirm** the parameters and edits.

For English request, use e.g.:

> The simulation finished successfully. I saved the source, rundir files, effective parameters and modification evidence to the local change log: [change log](<log-link>). Please inspect it and confirm whether the modifications and final parameters match what you intended. If anything differs, tell me what to correct; I have not changed or rerun the completed simulation.

For Chinese requests, use the equivalent clear Chinese confirmation sentence, linking the local log. If the simulation is not yet verified complete or local archival is incomplete, say what exists (including earliest retained evidence) and what is pending; never ask for “successful log confirmation” when no successful log was delivered. A file link is not the user's confirmation; wait for their response before treating it as approved, and take direction before reverting or resubmitting.

### 8.5 Concise final report

Include new run path as this run's actual fact (never put it in generic skill templates), mechanism/met/grid/levels/dates, initial Restart provenance/time calibration, **selected and actually applied periodic Restart interval**, relevant diagnosis edits and CMake result; jobname/ID, allocation and requested vs observed status, last timestamp/output and time. For a queued, failed or running job, explicitly give the 5-second quick-check result if available (confirmation only, with no detected error means it passed that check only), then the 30-second runtime check status or why it wasn't reached (e.g. confirmed error ended monitoring). For a started job without completion evidence, give observed progress and the measured ETA (timestamp with timezone and estimate range), or explain the measurement is unavailable if RUNNING alone. Use actual completion time after success, not an invented ETA. While still RUNNING, explicitly state what remains to check. After success include local log link, validation/coverage and confirmation request in the user's language. Keep secrets out of all artifacts and messages.

## 完成判定与交接（必须满足后才进入下一步）

- 这是整个序列的第 8 步（最后一步）。向用户给出与证据一致的状态：已确认失败（原因证据、最后模拟时间、无自动改码或重交）、仍在 PENDING/RUNNING（当前证据与可用 ETA/不可用原因），或已核实 COMPLETED（`0:0`、无致命错误、正常结束、所需产物）。
- 只有核实正常完成后，且在用户明确确认本地归档目的地及新建目录权限后，才写入本地修改日志并请用户审阅确认；链接不等于用户确认。
- 若任务仍在排队或运行，后续监控继续留在第 8 步按用户指示进行，不自动进入其他步骤，不擅自改资源或重交。

交接汇报格式（使用用户当前语言）：在回复末尾固定给出两部分——① `当前步骤：8/8 检查任务` 及本步已核实的证据、完成状态和仍待解决的事项；② `下一步将要做什么`：本步（8 检查任务）是最后一步，没有第 9 步。后续动作取决于任务状态：若任务仍在 PENDING/RUNNING，后续监控和进度检查只留在第 8 步内按你的指示进行，不写成功日志、不自动重交；若已核实正常完成且本地归档获批准，下一步只是请你审阅修改日志并确认参数与改动。需要你做的：说明是否继续查看进度/监控，或审阅当前报告与日志。 若本步尚未完成，则写清本步还差什么，并说明完成本步后将进入的下一步动作（仍须先完成本步并获你确认）。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
