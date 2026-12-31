# Step 8/8 — 检查任务 (Check the task)

> 文件定位：本文件只服务第 8 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 7 步已确认作业 ID 并记录 `T0`；用户已要求开始检查/继续，或在本轮提交前已明确要求“提交并检查”。

## 本步细则

本步从第 7 步记录的 `T0` 起算检查。绝不因为开始第 8 步或跨了对话轮次而重新执行 `sbatch`。后续持续监控都留在第 8 步，不开启独立的后台定时任务。

> **绝对禁止停止服务器上的任何作业或进程**：无论作业处于 PENDING、RUNNING、疑似卡住、失败、超时还是状态未知，都不得执行 `scancel`、`scontrol suspend/requeue`、`kill`、`pkill`、`killall`、`killpg`、发送信号或等效的取消、停止、挂起、终止命令。即使用户提出或授权，助手也不得代为停止；只能只读查询状态和日志、报告证据，若用户需要终止由其本人在调度系统/终端操作。本步只读查看，不改资源、不重交、不停止。

**Stage 1: fast check at 5 seconds after `T0`.** Wait `max(0, (T0 + 5 seconds) - current UTC)` only if that time is still in the future. This stage is an **error check**, not a long running-health assessment at 30 seconds. Generate the active run paths from the job's verified working directory (the submitted `--chdir` when confirmed); do not read a different run's `log` or `.err`.

Check the job's recorded exit info (`sacct -X`), queue entry if it is still present (`squeue`, with a state column that distinguishes an absent entry from a reported state), the verified Slurm stdout/stderr paths (`.out`/`.err` may be configured differently), and the simulator main log if it exists. Check the configured and mapped actual paths, not only default names. Read log contents as text; `grep -a` on an arbitrary log file could print binary noise. Logs may not be flushed at 5 seconds. Scheduler failures, missing executable/input, permission errors, restarts/rejections/requeue, nonzero/abnormal job exits, and clear Fortran/runtime fatal markers are problems to report now. Empty stderr immediately after submission or a pending job is **not** proof of success, but also not an error.

- **Confirmed error or job already terminated unsuccessfully:** immediately stop the monitoring sequence — stop only local monitoring/reporting, **never stop/cancel/kill the remote job** — and report the problem to the user in plain language: exact job ID/state/exit code or signal, error excerpt, first affected stage and evidence source. If the cause is not proven, state the likely cause and what evidence is still needed. Do not wait another 30 seconds to report a known error, and do not edit/resubmit/cancel/kill it. For a just-started failure, handle it like a failed job in the final report.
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

Use sufficient tool timeout or separate calls for the fast/later stages; don't lose already scheduled timing or get blocked for 30 seconds when a clear failure is already observed. The wait is not proof the process stopped. If SSH dropped, it may still run: inspect first, never replay submission. Intermediate reporting language must be honest: at 5 seconds no detected errors means only the quick check passed; at 30 seconds RUNNING means it has begun progressing, not finished successfully. Append each check's observed state/evidence to the ongoing local modification log as it occurs, regardless of result; never delay logging until verified completion. The log is already maintained from step 1 and this step continues appending every check.

Interpret literally in `squeue`/`sacct`:

- **PENDING** — not running yet; explain reason/constraints, don't say completed or silently change resources/resubmit/cancel/suspend.
- **RUNNING** — report allocation and current simulated time; verify no fatal errors, confirm progress across timing observations. Compute an ETA and tell user when both run start and progress evidence are available (below); otherwise report what is unknown. The local successful-run log remains pending. Even if the job stalls, times out, or appears unhealthy, only report evidence; never stop, cancel, suspend or kill it.
- **COMPLETED** — verify scheduler state/exit `0:0`, no fatal stderr/runtime error, normal model ending and requested artifacts before calling success. Buffered stdout or an output not yet due is not automatically a crash; check requested frequency/time. Once verified, report the actual finish time (not an ETA), append the final completion evidence and SUCCESS conclusion to the already-running local log, then ask the user to review and confirm it.
- **FAILED/CANCELLED/TIMEOUT or nonzero exit** (may appear as `46:0` or `11:0`) — read `sacct`, `.err`/runtime stderr traceback (`SIGSEGV`, `forrtl` etc.), main log flags (`FATAL`, `error termination`) and last timestamps. Report evidence and options immediately; default no automatic edit, cancellation, termination or resubmission. If a job already shows CANCELLED/TIMEOUT, that is scheduler-recorded history — inspect only; never run a cancellation command yourself. Prior failure evidence must remain; authorized repair gets separate change/try records and new job ID.

**Estimate finish time only from observed progress, in the user's language.** “RUNNING” alone is insufficient. First tally/confirm remaining simulated time `R` from the start, configured exclusive end and actual last-completed simulated timestamp in the startup/runtime log. Be explicit about incomplete heartbeat intervals and planner wording; do not turn requested/config total into actual completed time. Use at least **two distinct simulated timestamps with distinct measured UTC observation times**, in a stable progress-producing stage; the short first check often has insufficient progress, so don't fabricate an ETA from scheduler “RUNNING” status. If two observations are not available yet, report that the ETA is currently unavailable and check at the next natural progress checkpoint. When the requested submission check is the 5-second and 30-second pair, the exact ETA can instead be given with the 30-second report (if dates advanced) or after another scheduled observation, not by delaying the required status report to accumulate timing data. Define removed startup overhead carefully by the observation anchor (e.g. progress advancing `d` simulated seconds per stable measured `dt` elapsed seconds between two UTC observations). Do not divide by CPU time/scheduler elapsed if measuring from an earlier job start with unmet startup overhead.

```text
Observed throughput = Δ simulated time / Δ observed wall time  (same units)
Remaining time ≈ R / observed throughput
Estimated finish (UTC) ≈ final observation UTC + measured overhead + R / observed throughput
```

Exclude queue wait and non-running gaps from the throughput interval; if job starts later, use its actual scheduling start and last completed date/time to expose startup overhead. For a running job, retained startup overhead up to the first progress observation already consumed part of total wall time: estimating from its last progress point adds remaining work; estimating from scheduling start includes a measured or reasonably bounded allowance for initialization/IO. Add any known, evidence-based systematic paused periods separately and do not blindly subtract a similar benchmark's speed as if it were this job. If only submission time is known and no separated queue start, don't give false precision. PENDING/inactive jobs may have resource/hold time; show its queue status rather than inventing a stable runtime. Save numeric source timestamps, measured elapsed, progress numerator/denominator and calculation basis for the final report.

Report the ETA as a **UTC timestamp plus user's local timezone where practical** (or the explicit UTC instant and unambiguous relative estimate), with a range when startup, heterogeneous load, a long pause, output bursts or few samples make it uncertain. State it is an estimate with observed speed, not a promised completion time. Very short samples have wider uncertainty, a stall or stalled progress invalidates extrapolation, and a clear error cancels/revises it. If the run is already complete use actual time; if PENDING unable to estimate clearly say why and next check. Do not fabricate minutes/seconds or silently assume nominal throughput from another experiment.

## 全程本地修改日志（从第 1 步持续追加）与第 8 步收尾

### 8.1 连续记录时机、位置与逐文件修改过程

- **不是成功后补写。** 从第 1 步起，每执行一步（以及一步内每次有意义的文件改动/观察）就立即把结构化条目追加到本次启用中用户明确批准的本地持续日志。排队、运行中、失败、超时、中断、阻塞和成功都必须如实记录；成功只影响最终状态结论，不影响是否写日志或是否已有日志。绝不能等核实正常完成才开始写。
- **位置与权限（第 1 步确认）。** **Local** 仅指发起任务这台机器上、用户批准的持续日志位置（目录或文件），不是运行 GEOS-Chem，也不是在本机搜索模型。第 1 步登录问题解决后已单独询问并取得本次启用的日志路径及创建/追加许可；不得自行改用桌面/工作区等未授权位置，不得覆盖已有日志。若尚无获批位置或写入失败，如实说明，先请用户确定可写位置并补齐记录，不得宣称本步有完整日志或继续下一步。
- **文件与编码。** 在用户批准的目录中维护追加式 UTF-8 的 `modification-log.md`（人读时间线）与 `changes.tsv`（机器可读逐文件事件账）；不覆盖旧条目，只追加新条目。**日志自身的追加是记录载体，不在 `changes.tsv` 里递归记录日志文件本身的字节变化。** 不在日志记录任何密码、私钥、口令短语、token、登录 JSON 内容、完整敏感环境或 `.ssh` 私钥材料；只记录“已使用用户提供的登录配置/路径（内容已隐去）”。
- **每步每条人类可读日志必须写清：** UTC 时间（及适用时本地时间）、`Step N/8 <名称>`、状态（进行中/已完成/失败/阻塞/等待确认等）、操作与只读查询的关键命令/工具及退出结果、用户决定/授权依据、查看/读取的文件清单与关键发现；若有文件改动逐一列出。**若本步只读，也必须明确写出“本步未修改任何服务器或本地业务文件（0 个文件改动；日志自身追加除外）”，不能不写。**
- **每一个文件的修改过程都必须追加记录**（由手工或脚本/工具执行的新建、编辑、追加、临时文件+原子替换、复制、移动/重命名、删除、符号链接改指向、权限或时间元数据变更等），`changes.tsv` 每个事件一行，至少含：`event_id`、`utc`、`step`、`scope`（remote/local）、`path`、`operation`、`tool_or_command`、`reason_and_authorization`、`before_state`、`process`、`after_state`、`verification_result`、`evidence_ref`。其中：
  - `before_state`：文件此前不存在写 `absent`，否则写修改前 SHA-256、大小、必要的旧值/原件或备份快照路径；
  - `process`：具体如何改的（如读取→临时文件写入→重新读取校验→原子替换；每次中间编辑/重试分别追加自己的事件，保留此前事件不覆盖）；
  - `after_state`：修改后是否存在、大小、SHA-256、新值/差异或对应最终原文，以及读回验证结果；失败的命令/写入也要记录错误和实际状态，不写成已改成功或未改。
  - 对二进制 NetCDF 时间属性：记录修改前/后属性与时间/轴校验、修改命令和数组数据未变的验证；不能只写一句“已修改”。
  - 对**批量复制或工具生成**的大量文件（如复制整个源码树、`createRunDir.sh` 模板产物、CMake/make/install 产物），记录命令/工具与退出码、生成/修改的目录清单、文件总数、新增/修改/未变计数、关键文件逐项 SHA-256，并把完整路径/哈希清单写入批准的日志证据目录（如 `artifacts-manifest.tsv`）供回查；不得把生成改动写成“无改动”，也不得声称逐字节人工审阅了未列的批量产物。关键/手工编辑文件必须逐文件留有修改前后证据。

### 8.2 参数与改动记录（每步持续更新）

建议日志包（名称可随现场调整，但记录含义不得缺失）：

```text
modification-log.md               append-only human-readable timeline, one entry per step/event
changes.tsv                       append-only per-file event ledger (before/process/after/verification)
parameters.tsv                    effective/default/discovered/revised values, updated as decisions occur
parameter-changes.diff            accurate baseline text patch for actual text edits where applicable
evidence-original/                baseline snapshots/config/source/attribute content captured at edit time
evidence-final/                   corresponding files/values/hashes after each change
artifacts-manifest.tsv            origin, local relative path, operation, hashes, size, timestamp/step, job ID
checksums.sha256                  local log/evidence integrity, refreshed after each step
```

- 人类可读日志用**用户当前语言**写；键名/代码摘录逐字保留。包含步骤时间线、操作和授权、每处文件或参数改动前后内容及理由、哈希及证据链接、覆盖范围和未知项；只有核实正常完成后才在最终状态写成功，先前记录保持原样追加不篡改。
- `parameters.tsv` 使用制表符，至少含 `parameter`、`scope`、`source_or_value`、`final_value`、`basis`、`status`；发现/决定/修改后即更新（追加新行而非覆盖旧状态），覆盖：
  - mechanism/met/grid/resolution/vertical levels/dates/data root/emissions and HEMCO read switches；
  - initial Restart input + copies, calibrated metadata before/after, time coordinate, variables/dims, values unchanged validation；
  - explicit periodic Restart settings `.frequency`/`.duration`, original `'End'` or operator, interpretation, user's decision; distinguish from input restart；
  - enabled diagnostics, DryDep additions/count/name, sampling/output paths/duration/mode and EXPID；
  - actual compiler/toolchain and library prefixes, build macros/flags, installed executable and attributes; allocation, job name/partition/node/tasks/CPUs/threads/walltime/workdir, actual launcher, log/error destinations and runtime status；
  - actual default/inherited, requested, observed and revised values, never conflating default with effective. Read back startup settings and cite where configured elsewhere (environment/version) rather than guessing. Credential-free scientific and configuration evidence stays intact.
- `changes.tsv` 与时间线只记录实际观察到的修改：范围（source/rundir/nested build config/scheduler/input data attributes）、文件、行/符号、修改前/过程/修改后、执行者授权、结果和证据引用。重建证据不是“另一次编辑”。源码无改动时明确写 0 处改动并保留基线哈希/快照，不编造改动或throwaway patch。模板上游可能已含自定义内容：区分继承内容与本任务所做改动。NetCDF `ncatted` 等二进制属性改动用属性/时间读回和数据一致性验证；可读文本可附精确差异。中间编辑按事件逐个追加，最终文件副本表示生效状态，日志保留完整变更轨迹。不得声称未核实的原始基线与从别的运行继承的改动。

### 8.3 源码、rundir 配置和生成产物的过程证据

- **在发生时收集，失败或运行中也保留。** 每次源码/配置改动前保留可得的原件/快照/哈希，改后立即保存对应结果与校验（尤其是文本手工修改逐文件完整原文/差异、NetCDF 属性前后值）。只读收集实际使用的 `CodeDir` 真实目标/版本和 `cwd`/rundir 映射；不通过事后编辑共享代码、热缓存或重跑冻结。SFTP 只读复制不改运行。
- **成功后最终核对（只是收尾，不是首次写日志）。** 正常完成后，再对照持续记录确认最终生效状态与证据一致、所有实际改动均有前后记录，并对未逐文件内联的批量产物/未变源码给出诚实的清单或范围说明。
- `artifacts-manifest.tsv` 对每个保留项映射：类型（source/rundir/build-config/scheduler）、原位置、本地相对路径、符号链接→目标、纳入理由、内容是否改动、字节数、SHA-256、时间戳/步骤或基线参考、作业 ID。`checksums.sha256` 校验本地证据/日志完整性。区分完整文件内容与仅元数据条目。
- GEOS-Chem 参与源码（如 `Interfaces/GCClassic`、`GeosCore`、`HCM`/HCO 接口、`History`、`GeosUtil`、按机制用到的 `KPP`）中，每个被实际修改文件保留完整修改前/后内容及逐次差异；不能只归档一个 diff 而丢上下文。未改动源码可记路径与基线哈希、按需保留清单；不把技能或旧源码误作实际运行的代码。对生成 `.F90`/界面文件记为生成产物。
- rundir/config：逐项记录实际写入的 `geoschem_config.yml`、`HISTORY.rc`、`HEMCO_Config.rc`、自定义参数、运行/Slurm 脚本、环境/编译设置和实际入口目标；保存逐改动值、前后完整文本/哈希，不覆盖旧值。NetCDF Restart：保留关键 `ncdump` 属性修改前后、时间/轴验证、哈希/大小，避免无必要复制巨大二进制（除非用户批准）。
- nested/generated build：记录 CMake/make 命令、退出码、配置、实际新增/变更 KPP/接口生成文件和构建输出清单/数量/哈希摘要或选择规则；不把批量产物谎称全文本备份。可复现产物以构建缓存/清单/哈希标识。

### 8.4 写入校验与最终确认

- 每次追加后读回日志/TSV 验证条目可读、UTF-8 正确、前后哈希证据存在且无凭据；Windows 旧编码问题用 UTF-8 避免。若当前步骤日志未成功写入或校验失败，先如实向用户报告日志缺口并请求可写位置/修正，不把该步说成“已记录完成”。
- 第 8 步每次检查（PENDING/RUNNING/失败/正常完成）均立即追加：UTC/`T0`、状态/退出码/关键日志摘要或完整证据引用、ETA 依据或未知原因、文件/产物有无变化；若作业输出产生新的日志/诊断文件，记录路径、时间、大小/哈希和是否由运行生成。**若仍在 RUNNING 或失败，只记录实际状态和下一步监控；绝不写成成功。**
- 只有核实 `COMPLETED`、退出码 `0:0`、无致命错误且所需产物确认存在后，才追加 `FINAL STATUS: SUCCESS` 类型最终结论（用户语言），并将最终参数/产物证据与持续日志一并请用户审阅确认。链接不等于确认；若还在运行或日志尚未完整，明确说当前日志已有内容、缺什么，绝不冒充成功归档。用户要求补正时按指示处理，不覆盖既有事件。
- 英文成功确认示例（按用户语言等价表述）：
  > The simulation finished normally. The ongoing local modification log — including each step's file-change process and final verified evidence — is at [change log](<log-link>). Please inspect it and confirm whether the modifications and final parameters match your intent. If anything differs, tell me what to correct; I have not changed or rerun the completed simulation.

### 8.5 简洁最终报告

最终报告包含实际新运行路径（本运行事实，非技能默认）、机制/气象/网格/层数/日期、初始 Restart 来源与时间校准、**选定且实际生效的周期 Restart 间隔**、机制源码改动结果与 CMake 结果、作业名/ID、资源申请与实际状态、最后时间/输出等。排队/失败/运行中必须给出已得的 5 秒快查结果（仅确认；无错不等于成功）、30 秒检查状态/未到原因、已观测进度与带时区 ETA 范围或为何无法估计；成功用实际完成时间。始终给出持续日志链接/路径、当前状态与实际覆盖/限制：成功时附最终核验证据和确认请求；失败/运行中时说明已有日志及下一步继续记录/监控，不宣称最终成功。所有日志/产物不得含凭据。

## 完成判定与交接（必须满足后才进入下一步）

- 这是整个序列的第 8 步（最后一步）。向用户给出与证据一致的状态：已确认失败（原因证据、最后模拟时间、无自动改码或重交）、仍在 PENDING/RUNNING（当前证据与可用 ETA/不可用原因），或已核实 COMPLETED（`0:0`、无致命错误、正常结束、所需产物）。
- 本步每次检查结果/观察到的文件变化均已立即追加到用户批准的持续本地日志（该日志从第 1 步起已按每步/每文件修改过程持续维护）并读回确认；未因等待成功而漏记。若仍在 RUNNING/PENDING 或失败，日志已存在且只记实际状态；只有核实正常完成后才追加最终 SUCCESS 结论并请用户审阅确认（链接不等于确认）。
- 若任务仍在排队或运行，后续监控继续留在第 8 步按用户指示进行，不自动进入其他步骤，不擅自改资源、重交或停止；每次后续观察继续追加日志。
- 全程未执行任何停止、取消、挂起、终止或杀进程命令；即使观察到失败或超时，也只报告证据，由用户决定并由用户本人处理终止操作。

交接汇报格式（使用用户当前语言）：在回复末尾固定给出两部分——① `当前步骤：8/8 检查任务` 及本步已核实的证据、完成状态、仍待解决的事项，并说明本步观察/文件变化已追加到本地持续日志（给出路径/本次条目）；② `下一步将要做什么`：本步（8 检查任务）是最后一步，没有第 9 步。后续动作取决于任务状态：若任务仍在 PENDING/RUNNING，后续只读监控和进度检查留在第 8 步内按你的指示进行，每次继续追加实际状态日志，不写成功结论、不自动重交、不停止作业；若已核实正常完成，才追加最终 SUCCESS 结论并请你审阅持续修改日志与最终参数、产物后确认。需要你做的：说明是否继续查看进度/监控，或审阅当前报告与日志并确认。 若本步尚未完成，则写清本步还差什么，并说明完成本步后将进入的下一步动作（仍须先完成本步并获你确认）。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
