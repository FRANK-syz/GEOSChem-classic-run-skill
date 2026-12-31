# Step 7/7 — 提交并检查任务 (Submit and check the job)

> 文件定位：本文件是最后一步（7/7），包含 Slurm 脚本准备、单次提交、5 秒/30 秒自动检查、后续监控、全程日志与收尾。使用前第 6 步必须已完成并获用户确认进入本步；本步开始后不再单独询问提交或开始检查的确认，也不需要读取其他检查步骤文件。

## 进入本步的前提

第 6 步全部参数（含用户选定的周期 Restart 间隔）已读回核对并获用户确认；用户已确认第 6 步完成或明确回复继续进入第 7 步。第 7 步是最后一步，原第 8 步“检查任务”已并入本步。

### 自动执行与确认边界

- 第 1–6 步的步骤确认仍然有效。**一旦第 6 步完成并获确认进入本步，就直接按启动方案、前序步骤已经确定的值、现场核实值和本规则默认值执行：准备/核对脚本 → 只提交一次 → 自动做 5 秒和 30 秒检查。不得再暂停询问“是否提交”或“是否开始检查”。**
- 不要重复询问用户已经给出的信息。仅在无法生成合法可运行脚本的关键事实缺失时请求补充，例如现场无法查到的分区名，或站点无法提供默认 16 核且用户需指定可用核数；这是补充缺失输入，不是再次请求确认。若脚本可先修正填写错误，则修正并记录后继续。
- 用户明确指定了其他核数、资源或监控要求时直接采用；未指定的运行资源使用下方 16 核默认。本步不再是“确认后提交”，但仍须遵守第 2 步起的目录许可、第 6 步参数结果及绝对禁止停止服务器作业的规则。

## 本步细则

本步包含 Slurm 脚本准备核对、**单次**提交、5 秒早期错误检查、30 秒运行检查、必要时后续监控与收尾。如果启动方案中包含作业资源、分区、时长等作业要求，直接在本步映射为具体脚本选项，并按下面的默认16核规则核对。以下作业输入来自用户、启动方案或当前现场核实；不再为提交或开始检查另设确认环节。先核对：

### 快速路径（先按此执行）

1. 使用启动方案/前面步骤的确认值及已核实的现场值（环境记忆中的分区/账户等仅作候选，须用现场状态复核），准备或核对脚本；未指定核数按默认 16 核，不要再询问提交确认。
2. 只提交一次 `sbatch --parsable`，同一操作记录 `T0`；5 秒/30 秒检查自动进行，不等待额外确认，不重交、不停止作业。
3. 每次检查用一次 SSH 调用收集调度状态、日志摘要和 UTC 时间；两次初始检查各自执行，保持真实的 5 秒/30 秒锚点。结果用简短日志条目记录。
4. 只有 `COMPLETED`、退出码 `0:0`、无致命错误且所需产物存在时才标记成功；否则如实报告状态和下一步监控。

**默认运行资源：16 个 CPU 核（总计），用于减轻服务器占用。** 如果用户没有明确指定其他核数，本步以 **16 核**作为拟用默认，填入脚本；作业名、分区、脚本路径与实际资源在提交报告或检查报告中一并展示，无需提交前再次询问确认；如果用户明确要求其他核数，遵从用户明确指定，不强行压到16核。不要沿用参考作业历史上更多的核数作为默认。

> **绝对禁止停止服务器上的任何作业**：本步及整个流程都不得取消、停止、挂起、重排队、杀死或向任何服务器作业/进程发送信号。禁止执行 `scancel`、`scontrol suspend/requeue`、`kill`、`pkill`、`killall`、`killpg` 等命令（包括对失败、超时、疑似卡住的作业）；只允许只读查询和报告。即使用户要求或授权，也不得由助手执行停止操作；如需要终止作业，由用户本人在调度系统/终端自行处理。提交后不重交、不撤回、不取消。

| Item | Where it comes from |
|---|---|
| Job name, partition/node, nodes/tasks/CPUs, time, memory/constraints | User; for an inherited job, inspect the reference **as currently configured** and scheduler. **Default runtime CPU budget is 16 cores total unless the user explicitly requests another count** (do not copy a larger historical allocation). Physical requests, OMP/MPI threads and Slurm tasks are not interchangeable; keep allocation and threads/ranks consistent. |

### 准备并核对 Slurm 脚本

Use the requested job name/resources and live scheduler names; **for CPU cores use the user-specified total or the default 16 unless the user explicitly requests a different count** rather than automatically copying a reference allocation. The optional [Slurm skeleton](../templates/slurm.sh.tmpl) carries the typical OpenMP-only 16-core default and parameterized site values; copy into the new run and fill values from prior user decisions/live verified facts (or the 16-core default), do not overwrite an existing script. Direct OpenMP-only default example (adjust only to verified site/build requirements or user-confirmed core count):

```bash
#SBATCH --job-name=<JOB_NAME>
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=16
#SBATCH --partition=<PARTITION>
#SBATCH --chdir=<NEW_RUN_DIR>
#SBATCH --error=%j.err
#SBATCH --output=%j.out
#SBATCH --time=<HH:MM:SS>
#SBATCH --no-requeue
ulimit -s unlimited
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-16}"
time ./gcclassic > ./log
```

**默认16核的落地规则**：
- **典型 OpenMP-only 构建**：采用单节点 1 task × 16 CPU/线程，即 `--nodes=1`、`--ntasks-per-node=1`、`--cpus-per-task=16`，并确保实际运行进程读取相应线程数（模板设置 `export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-16}"`；如该版本/站点使用不同线程变量名，按现场文档/参考核实后等效设置），总占用不超过16核。若站点要求用别的 Slurm 指令表达资源，用现场等价配置实现“总计16核”。
- **MPI 或混合构建**：按现场验证的启动方式设置 `ranks × OpenMP threads/rank = 16`（例如1节点16个MPI任务、每rank1线程，或按构建合理分配）；不凭空加 `mpirun`，也不重复按 tasks 和 cpus-per-task 相乘超额申请。若实际只支持其它并行方式，用确认后的等价布局，总计仍不多占服务器核数。
- **用户明确指定其它核数或站点限制无法给16核**：按用户确认值/现场可用资源配置，明确告诉用户并记录实际请求；不超卖，不把参考作业历史更多核数当作默认。若用户没有另行指定但站点无法满足16核，先询问用户可用核数再提交。
- Omit/comment unsupported or unrequested memory/node pinning unless confirmed; never invent memory. Bind job cwd with `--chdir` or verified equivalent so inputs resolve from the new run. If reference runs `./gcclassic` directly, do not spontaneously add `mpirun`; add it only when build/site requires. Verify whether OMP threads must be explicit, actual CPU use, and Slurm task counts: **requested cores and actual OMP threads/MPI ranks must agree with the confirmed 16-core default (or user-specified count), with no oversubscription.** Check syntax/read back directives and paths, appropriate file permissions, available partition/queue. No extra miscellaneous scripts needed when only running the model.

### 自动单次提交（进入本步即执行，不另行询问确认）

第 6 步确认后进入本步，直接执行一次提交，不得再暂停询问“是否提交”。提交前只做必要的只读核对和资源/线程一致性检查；关键现场事实缺失才询问，可自行修正的填写问题修正并记录后继续。随后只执行一次：

Record UTC time immediately after the successful `sbatch --parsable` response as the timing anchor `T0` **in the same operation**; do not count time spent composing a report as post-submit wait. For the English or Chinese request, task-check progress and the report use the user's language.

```bash
cd "$NEW_RUN_DIR"
sbatch --parsable slurm.sh
```

Capture the job ID (strip `;cluster` on `ID;cluster`). It is evidence of queued submission, not completion. If timeout leaves outcome uncertain, **do not submit again**: inspect scheduler/processes/current user's queue and job files; reuse a confirmed ID or report what is uncertain. Determine actual scheduling start separately (for example Slurm `Start` UTC); wall-clock time since submission can include queue wait.

提交后不要以“已拿到作业 ID”结束整个流程：立即继续本步内的自动检查并持续追加本地日志。提交回执只证明排队/受理，不证明运行成功；本步最终状态取决于调度器和运行日志证据。把提交结果、`T0`（UTC）和脚本路径写入报告。

### 运行日志：简短记录脚本改动、提交与检查

按主管规则写同一个 `modification-log-<run-id>.md`，只记摘要，不粘贴长命令输出或逐文件哈希：

- **脚本/文件改动**：若手工改写或新建了脚本代码，用“源码/代码修改”结构记录文件、总行数、改动行数与行号、具体改动内容、简短目的；普通文件/参数改动归入“其他改动”摘要。仅沿用已有脚本时写“脚本未改动”。
- **提交结果**：用一两句话记录提交结果、脚本路径、作业 ID、`T0`（UTC）、资源与退出状态；资源/时长等选择写入“决策结果”表。不要记录凭据。
- **检查结果**：5 秒、30 秒及后续每次检查按 UTC 各追加一行简短状态（如 PENDING/RUNNING/FAILED/COMPLETED、退出码、进度、ETA 或未知原因）；提交回执不是成功。
- 明确记录未执行停止、取消、挂起或杀进程命令。日志追加并读回成功后才报告本步完成。

## 检查阶段（已并入第 7 步）

**自动检查（不另行询问确认）**

提交并记录 `T0` 后，立即在本步内自动按 `T0` 执行下面的 5 秒和 30 秒初始检查，不再询问用户“是否开始检查”，也不等待单独的进入检查确认。绝不因进入检查阶段或跨对话轮次而重新执行 `sbatch`。后续持续监控都留在本步（7/7）内，不开启独立的后台定时任务。若本步开始时作业 ID 已确认且 `T0` 已记录（例如因工具中断后继续），沿用它继续，不重交、不重置计时锚点。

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

**每次检查只开一次 SSH 调用：** 把该次检查所需的只读命令合并成一个复合远程命令/一次 `ssh_exec.py` 调用，按调度器、日志、进度、当前 UTC 分段输出（每段保留明确标签/退出码）；不要在 5 秒或 30 秒的时间点逐条命令多次重连。5 秒与 30 秒检查仍分别在各自最早可行时间执行，不能把两者合并成一次先等待 30 秒再查的长调用。查询失败只重试该只读检查，绝不重交作业。

Use sufficient tool timeout or separate calls for the fast/later stages; don't lose already scheduled timing or get blocked for 30 seconds when a clear failure is already observed. The wait is not proof the process stopped. If SSH dropped, it may still run: inspect first, never replay submission. Intermediate reporting language must be honest: at 5 seconds no detected errors means only the quick check passed; at 30 seconds RUNNING means it has begun progressing, not finished successfully. Append each check's observed state/evidence to the ongoing local modification log as it occurs, regardless of result; never delay logging until verified completion. The log is already maintained from step 1 and this same step (7/7) continues appending every check.

Interpret literally in `squeue`/`sacct`:

- **PENDING** — not running yet; explain reason/constraints, don't say completed or silently change resources/resubmit/cancel/suspend.
- **RUNNING** — report allocation (requested cores and actual CPU/thread usage should match the default 16-core budget or user-specified count) and current simulated time; verify no fatal errors, confirm progress across timing observations. Compute an ETA and tell user when both run start and progress evidence are available (below); otherwise report what is unknown. The local successful-run log remains pending. Even if the job stalls, times out, or appears unhealthy, only report evidence; never stop, cancel, suspend or kill it.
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

## 本地运行日志（从第 1 步持续追加）与第 7 步收尾

### 7.1 单一日志文件与简短写法

- **位置固定：** 从第 1 步起，只在**用户运行本次对话的本地文件夹**（当前会话本地工作目录）维护一个追加式 UTF-8 Markdown 日志 `modification-log-<run-id>.md`。绝不写到 SSH 服务器、远程 workspace/rundir 或通过远程命令创建；不另建日志子目录，不改动该本地文件夹其他文件。`<run-id>` 用会话/时间等无凭据标识；同名已存在就用新 run-id，不覆盖旧日志。运行记忆文件仍只由 `run_memory.py` 维护。
- **及时追加：** 每步完成前、每个重要改动或选择发生时立即追加该步记录；失败、阻塞、运行中、成功都如实记录，不能等成功后才写。只读步骤写“只读，无文件改动”。只有核实正常完成后才把最终状态写成成功。
- **日志自身追加**是记录载体，不再写“修改日志”递归事件。不要写密码、私钥、口令短语、token、登录 JSON 内容或其它敏感信息。
- **一条记录建议格式（按需保留有内容的小节）：**

````markdown
## Step N/7 <步骤名> — <状态> — <UTC 时间>
**摘要：** 用 1–3 句简单的话概括本步做了什么、结果如何。

### 决策结果（仅当存在选择/决定）
| 事项 | 可选结果 | 最终选择/结果 | 依据 |
|---|---|---|---|
| 网格分辨率 | 2°×2.5° / 其它 | 2°×2.5° | 用户确认 |

### 源码/代码修改（仅当改了文件内代码）
| 文件 | 文件总行数 | 改动行数/行号 | 修改目的 |
|---|---|---|---|
| `path/to/file` | 1200 | +3/-1，L45–L48 | 修正…… |

**具体内容 — `path/to/file`：**
```diff
- 原代码行
+ 新代码行
```

### 其他改动（仅当存在）
| 文件/产物 | 改动概括 | 结果 |
|---|---|---|
| `geoschem_config.yml` | 关键字段旧值→新值 | 已核对 |
````

### 7.2 选择与决策：结构化记录结果

凡出现“选择哪个值/方案”或做出决定，都把结果写成 `决策结果` 表（或同等清晰的结构化列表），不要只埋在段落中。典型事项：登录/工作区是否复用或手工选择、源码方案及是否跳第 4 步、机制、气象场、网格/分辨率/垂直层数、Git tracking、运行目录新建/已有与路径、模拟日期、HEMCO/排放开关、初始 Restart、诊断输出、周期 Restart 间隔、作业资源/分区/时长、失败后的处理等。

至少写清：**事项、可选结果、最终结果和依据**（用户确认/用户启动时给出/默认规则/现场核实）。若用户选择默认值，直接写该值并注明“用户确认”或“默认规则”。自动提交和自动检查没有额外确认的部分记录其规则依据。

### 7.3 源码/代码修改：结构化文件、行数、内容和目的

只要文件内部**代码**被修改（GEOS-Chem 源码，以及手工新建/编辑的脚本或模板代码），在日志中用 `源码/代码修改` 表**逐文件**记录：

| 字段 | 记录要求 |
|---|---|
| 文件 | 修改文件的路径或清晰文件名 |
| 文件总行数 | 修改后文件的总行数 |
| 改动行数/行号 | 新增/删除行数及涉及行号，例如 `+3/-1，L45–L48`；纯替换标明变更行数 |
| 修改目的 | 用一句简短的话概括目的，例如“修正 Hg 输入检查逻辑” |

并在表下按文件给出**具体修改内容**：用紧凑的 diff 或修改前后关键代码片段，保留真实代码，不写“已修改某逻辑”这类空泛描述。多轮编辑时记录最终改动，并简述被回退/重试的尝试；无需粘贴整份文件，无需强制记录哈希，也不要求保存全文快照。工具自动生成的构建产物（如 KPP/接口文件）不逐行抄录，在“其他改动”中概括生成情况和结果。若本步没有代码改动，明确写“无源码/代码修改”并说明是否跳过。

### 7.4 其他改动、检查与状态记录

- 对配置、设置、脚本指令、内存记忆、复制/生成文件、编译产物、提交和检查结果，用简单摘要即可：写清文件/产物、改了什么（关键字段/取值用旧值→新值或一句话概括）和结果/错误。非代码改动不要求 SHA-256、修改前完整原文、修改过程转录、全量清单或校验和。
- 二进制 Restart/NetCDF 元数据改动写“属性旧值→新值”和结果；若需要验证数组未变，记“数组校验通过/失败”即可。常规构建/模板生成写清生成方式、数量/主要产物和成功或失败；不必逐文件哈希。只有用户明确要求或排障确实需要时，才额外保存哈希、长命令输出或清单，并保持简明。
- 第 7 步每次检查（PENDING/RUNNING/失败/正常完成）立即追加：UTC、`T0`、状态、退出码（如有）、简短进度/关键错误、ETA 及依据或未知原因；只有简短而有用的信息。**仍在 RUNNING、PENDING 或失败时只记真实状态，绝不写成成功。**
- 只有核实 `COMPLETED`、退出码 `0:0`、无致命错误且所需产物存在后，才追加最终 `SUCCESS` 结论，并请用户审阅日志与结果。链接不等于确认；日志未写成功前不得声称归档完成。

### 7.5 读回、失败处理与最终报告

- 每次追加后读回，检查内容可读、准确、简洁，代码修改记录确实包含文件、行数、具体代码和目的。若日志无法写入或内容不完整，如实报告缺口并请用户修复本地文件夹权限；不能改用服务器路径，也不把本步说成已记录完成。
- 最终报告沿用原有内容要求但保持简洁：实际运行路径、机制/气象/网格/层数/日期、初始 Restart 来源与时间校准、实际生效的周期 Restart 间隔、源码修改结果与 CMake 结果、作业名/ID、资源与实际状态、最后时间/输出。成功给出实际完成时间；排队/失败/运行中给出已得的检查结果、已观测进度与 ETA 或未知原因。始终给出 `modification-log-<run-id>.md` 的路径/链接、当前状态和限制；不把未核实结果写成成功。所有日志不含凭据。

## 完成判定与交接（本步为最后一步）

- **这是 7 步流程的第 7 步（最后一步）：提交作业与检查任务已在同一份步骤文件中合并。** 第 6 步已确认并进入本步后，直接准备/核对 Slurm 脚本并只执行一次 `sbatch --parsable`；已取得数值作业 ID、在成功返回的同一操作记录 `T0`（UTC），且提交后立即开始本步内的自动检查（超时结果不明只查队列、不重交）。全程未在提交或开始检查前再次请求确认。
- 用户未另行指定时，脚本/记录中的运行 CPU 核数为默认 **16 核**，且 Slurm 分配与 OMP/MPI 线程设置一致；若用户明确指定或站点限制确认了其它核数，已记录该值，不超配。
- 按 `T0` 已完成 5 秒早期错误检查并读回证据；若无已确认错误，已完成不早于 30 秒的运行检查，给出真实状态、进度观察、可用 ETA（含依据/时区）或明确说明尚不可用的原因。确认早期错误时已立即报告并停止本地监控，绝不等待不必要的 30 秒或自动重交/停止服务器作业。**初始检查是本步自动组成部分，不需要用户先确认开始检查。**
- 已按要求在当前对话本地文件夹的单一 `modification-log-<run-id>.md` 中简洁记录：脚本/文件改动（有代码改动用结构化文件/行数/具体内容/目的）、选择或默认决策表、提交结果与每次检查状态，并读回确认。若仍在 RUNNING/PENDING 或失败，日志只记真实状态；只有核实正常完成后才追加最终 SUCCESS 结论并请用户审阅（这是收尾审阅，不是提交/开始检查的前置确认）。
- 全程只做提交和只读查询，未执行任何停止、取消、挂起、终止或杀进程命令；即使失败、超时或卡住也只报告证据。
- 若本步完成初始提交与检查后作业仍处于 PENDING/RUNNING，监控留在本步内按用户指示继续，每次检查继续追加日志；不自动进入其他步骤、不擅自改资源、不重交；这是最终步骤的后续监控，不是新的步骤 8。
- 最终交付遵循本文件的 7.1–7.5：日志采用简短摘要；有选择就结构化记结果；代码改动结构化记录文件、总行数、改动行数/行号、具体代码与简短目的。状态如实，成功才写 SUCCESS，RUNNING/PENDING/失败绝不写成功。成功后最终报告包含真实运行路径、参数、资源、作业 ID、实际完成时间与日志链接。

交接汇报格式（使用用户当前语言）：回复末尾固定两部分——① `当前步骤：7/7 提交并检查任务`，给出本步已核实的提交证据（作业 ID、`T0`、脚本路径、请求资源）、自动检查状态（5 秒快查、30 秒状态/进度、ETA 或未知原因）、持续日志路径/本次条目及仍需补充的事项；② `下一步将要做什么`：本步（7/7 提交并检查任务）是最后一步，**没有第 8 步**，原第 8 步检查已并入本步。进入本步后的单次提交与 5 秒/30 秒初始检查是自动组成部分，无需你确认开始检查；若本步仍未完成（例如关键现场信息缺失、提交结果待核实或初始检查尚未完成），写清缺项并按本步规则补齐，不虚构作业 ID、检查结果或成功结论。后续取决于作业状态：若仍在 PENDING/RUNNING，继续只读监控留在本步内按你的指示进行，每次追加实际状态日志，不自动重交、不停止作业；若确认失败，报告证据与原因，由用户决定后续；只有核实正常完成后才追加最终 SUCCESS 结论，并请你审阅持续修改日志与最终参数、产物（链接不等于确认）。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
