# Step 7/8 — 提交作业 (Submit the job)

> 文件定位：本文件只服务第 7 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 6 步全部参数（含用户选定的周期 Restart 间隔）已读回核对并获用户确认。

## 本步细则

本步包含 Slurm 脚本准备核对与**单次**提交。如果启动方案中包含作业资源、分区、时长等作业相关要求，在本步映射为具体脚本选项并与用户确认后提交。先确认以下作业输入来自用户或当前现场核对：

> **绝对禁止停止服务器上的任何作业**：本步及之后任何步骤都不得取消、停止、挂起、重排队、杀死或向任何服务器作业/进程发送信号。禁止执行 `scancel`、`scontrol suspend/requeue`、`kill`、`pkill`、`killall`、`killpg` 等命令（包括对失败、超时、疑似卡住的作业）；只允许只读查询和报告。即使用户要求或授权，也不得由助手执行停止操作；如需要终止作业，由用户本人在调度系统/终端自行处理。提交后不重交、不撤回、不取消。

| Item | Where it comes from |
|---|---|
| Job name, partition/node, nodes/tasks/CPUs, time, memory/constraints | User; for an inherited job, inspect the reference **as currently configured** and scheduler. Physical requests, OMP/MPI threads and Slurm tasks are not interchangeable. |

### 准备并核对 Slurm 脚本

Use the requested job name/resources or the current verified reference settings, and live scheduler names. The optional [Slurm skeleton](../templates/slurm.sh.tmpl) is parameterized; copy into the new run and fill values, do not overwrite an existing script. Direct launch example:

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

### 提交（必须取得针对本次脚本和资源的明确授权）

如果用户尚未对当前这份脚本和资源明确授权提交，先展示完整脚本路径与关键资源，单独问是否提交。得到授权后只执行一次：

Record UTC time immediately after the successful `sbatch --parsable` response as the timing anchor `T0` **in the same operation**; do not count time spent composing a report as post-submit wait. For the English or Chinese request, task-check progress and the report use the user's language.

```bash
cd "$NEW_RUN_DIR"
sbatch --parsable slurm.sh
```

Capture the job ID (strip `;cluster` on `ID;cluster`). It is evidence of queued submission, not completion. If timeout leaves outcome uncertain, **do not submit again**: inspect scheduler/processes/current user's queue and job files; reuse a confirmed ID or report what is uncertain. Determine actual scheduling start separately (for example Slurm `Start` UTC); wall-clock time since submission can include queue wait.

第 7 步在“确认拿到调度器作业 ID 并记录 `T0`”时完成。提交回执只证明排队/受理，不证明运行成功。把提交结果、`T0`（UTC）和脚本路径报告给用户。

### 持续日志：记录脚本改动和提交事件

- 若在本步创建、填充、修改或复制了 Slurm 脚本/其他文件，逐文件按主管道规则追加：路径、操作类型、工具/命令、原因与用户授权、修改前状态/哈希（不存在写 `-`）、临时文件/原子替换等修改过程、修改后 SHA-256/内容证据及读回结果；仅沿用已有脚本未改动时明确记“0 个文件改动”。
- 记录用户对这份脚本与资源的明确提交许可；记录实际执行的唯一一次 `sbatch --parsable slurm.sh` 命令、返回的作业 ID、`T0`（UTC）、退出状态/错误（如有）。不要记录任何凭据。
- 明确记录本步未执行停止、取消、挂起或杀进程命令。日志追加并读回成功后才报告本步完成。

## 完成判定与交接（必须满足后才进入下一步）

- 用户已明确授权提交这份脚本；只执行了一次 `sbatch`，已确认数值作业 ID（若超时结果不明，已查队列而未重复提交）。
- 已在 `sbatch --parsable` 成功返回的同一操作中记录 UTC 时间锚点 `T0`，并向用户报告作业 ID、`T0` 和下一步“8 检查任务”。
- 已将脚本文件改动过程（或 0 改动）、提交授权、单次 `sbatch` 命令/返回作业 ID/`T0` 追加到持续日志并读回确认。
- 全程只做提交和只读查询，未执行任何停止、取消、挂起、终止或杀进程命令。
- 若用户本条消息已明确要求“提交并接着检查”，第 7 步完成后可直接接着读取第 8 步文件执行检查；否则等用户确认进入第 8 步。无论是否跨轮次，都保留真实的 `T0` 截止时间：若用户回来时已超过 5 秒，按实际已流逝时间立即做当前错误检查并如实标注，不得假装刚满 5 秒，更不得重交作业。读取 `references/step-08-checks.md` 后才执行检查。

交接汇报格式（使用用户当前语言）：在回复末尾固定给出两部分——① `当前步骤：7/8 提交作业` 及本步已核实的证据、完成状态和仍待解决的事项；② `下一步将要做什么`：下一步是 **8 检查任务**。它将会做：按提交时记录的 `T0` 执行 5 秒早期错误检查（确认失败立即报告、不自动重交）；无明确阻塞时做 30 秒运行检查与基于实测的 ETA；本地持续日志从第 1 步起已随每步追加，本步每次检查结果也会继续追加；只有核实正常完成后才在日志中记录最终成功结论。 需要你确认或提供：确认开始检查（若你在提交前已明确要求“提交并检查”，则满足第 7 步后直接开始）；若任务仍在运行，按指示继续监控并每次追加实际状态日志；若核实成功完成，审阅已持续追加的本地日志与最终参数、核验证据并确认。 在你确认或明确回复“继续/下一步”之前，我不会读取下一步文件，也不会执行上述动作。 若本步尚未完成，则写清本步还差什么，并说明完成本步后将进入的下一步动作（仍须先完成本步并获你确认）。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
