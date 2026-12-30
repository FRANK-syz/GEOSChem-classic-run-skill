<a id="中文"></a>

**中文** | **[English](#english)**

# GEOS-Chem Classic 集群运行 Skill

面向 **GEOS-Chem Classic（GCClassic）** 的通用 AI 技能，默认在用户通过 SSH 确认的服务器上运行。它把一次模拟组织为严格按顺序推进的八个步骤：**1 连接服务器 → 2 确认工作区 → 3 寻找 GEOS-Chem → 4 修改源代码 → 5 编译 → 6 配置参数 → 7 提交作业 → 8 检查任务**。

它不是一键运行脚本，不附带模型源码、输入数据、真实凭据或固定科学参数。仓库提供精简的门禁主文件、8 个步骤细则文件、登录范例、SSH 助手、排障参考和 Slurm 骨架。

## 分步工作流程与按需注入

本技能采用**文件层面的弱分步**：主文件 [SKILL.md](geoschem-classic-run-skill/SKILL.md) 只保留全局安全规则、步骤顺序和文件索引（约 9 KB，避免超长截断），各步技术细则放在独立的 `references/step-0N-*.md` 文件中。

- **进入第 N 步前才读取该步文件**：使用 `read` 工具读取当前步骤文件；`read` 读取文本文件不会触发工具结果中段裁剪。不预读后续步骤文件，不用 `skill` 工具重复加载，也不靠旧任务记忆替代当前步骤文件。
- **先确认前一步完成，再执行下一步**：前一步完成判定未满足或未获用户确认时，不读取下一步文件，也不执行下一步的命令、修改或写入。每步执行后汇报 `当前步骤：N/8 <步骤名>` 和已核实证据，并用“下一步将要做什么”说明下一步的具体动作与需要用户确认的事项，然后暂停等用户确认完成或回复“继续/下一步”。
- **排障不越级**：只有当前步骤发生实际错误时才按需用 `read` 读取 [troubleshooting.md](geoschem-classic-run-skill/references/troubleshooting.md)，诊断过程不改变步骤顺序。

| 步骤 | 当前步骤文件 | 本步做什么 | 完成判定（满足并确认后才读下一步文件） |
|---|---|---|---|
| **1. 连接服务器** | [step-01-connect.md](geoschem-classic-run-skill/references/step-01-connect.md) | 单独问服务器与 SSH 登录方式；可选私有登录范例交接；建立 SSH 后立即在远程执行 `pwd; ls`，返回登录路径与该目录 `ls` 原样结果。不查本机环境或模型。 | 已返回服务器登录路径与完整 `ls` 结果，SSH 身份确认、未搜索本机、未替用户选工作区；用户确认后继续。 |
| **2. 确认工作区** | [step-02-workspace.md](geoschem-classic-run-skill/references/step-02-workspace.md) | 逐个问题确认工作区与目录。接受绝对/相对路径、目录名、列表序号或模糊描述；助手在服务器上只读解析/匹配候选并展示完整路径。本步零写入、不搜 GEOS-Chem。 | 用户已用任意形式表达并由助手解析出具体路径，用户对解析出的工作边界、目标目录及（如新建）创建权限明确确认（回“对/第 N 个”即可）。 |
| **3. 寻找 GEOS-Chem** | [step-03-find-geoschem.md](geoschem-classic-run-skill/references/step-03-find-geoschem.md) | 仅在已确认范围内定向查找 Classic 源码、数据、参考运行、工具链与调度器；必要时对已授权路径运行 `createRunDir.sh`。 | 精确源码/数据/工具链路径和运行目录已报告并核实，未改源码、未编译。 |
| **4. 修改源代码** | [step-04-edit-source.md](geoschem-classic-run-skill/references/step-04-edit-source.md) | 只修改明确授权的新隔离源码副本并保留前后证据；无需改动时明确记录 0 处源码修改。 | 源码状态定型（已核对改动或已确认零改动）并获用户确认。 |
| **5. 编译** | [step-05-compile.md](geoschem-classic-run-skill/references/step-05-compile.md) | 在获准的独立 build 中核对编译器/库，配置、编译、安装并检查可执行文件与动态库。 | 各编译步骤退出码、`gcclassic` 可执行性与 `ldd` 检查通过，用户确认继续。 |
| **6. 配置参数** | [step-06-configure.md](geoschem-classic-run-skill/references/step-06-configure.md) | 设置并读回核对机制、气象（含固定气象年份机制核对）、日期、HEMCO/Restart、诊断字段与周期 Restart。 | 参数一致、初始 Restart 时间匹配、周期 Restart 间隔由用户明确选定，用户确认后进入下一步。 |
| **7. 提交作业** | [step-07-submit.md](geoschem-classic-run-skill/references/step-07-submit.md) | 核对 Slurm 脚本、资源与提交授权后单次执行 `sbatch --parsable`，同一操作记录 UTC 锚点 `T0`。 | 获得确认的作业 ID 和 `T0`；除非用户已明确要求提交后接着检查，否则等用户确认。 |
| **8. 检查任务** | [step-08-checks.md](geoschem-classic-run-skill/references/step-08-checks.md) | 按 `T0` 做 5 秒错误快查、确认失败即报、30 秒运行检查与实测 ETA；核实正常完成后才做本地证据归档。 | 如实报告已确认状态；成功归档仅在正常完成且本地目的地获授权后写入并请用户确认。 |

### 远程初始化的逐项确认

每次新启用都重新确认登录，即使之前用过同一台服务器。初始化阶段通常一次只问一个尚未解决的问题：先问登录方式（第 1 步），登录后再依次确认工作区（提示中注明“GEOS-Chem 模型位置”）、目标目录与创建许可（第 2 步）。**第 2 步不强制用户输入绝对路径**：接受相对路径、目录名、`ls` 序号或模糊描述，由助手以第 1 步登录目录（或用户指定的基准）为基准在服务器上只读解析/匹配候选，展示具体完整路径供用户确认（用户只需回“对”“第几个”）。新建目录在用户确认助手展示的路径后才算获得创建授权，但仍留到第 3 步才实际创建。如果用户在一条回复里主动给出多项明确答案，直接核对采用，不重复追问。

## 远程运行与安全边界

- **私有登录文件交接**：将 [登录范例](geoschem-classic-run-skill/templates/ssh-login.example.json) 另存为权限受保护的本机私人副本。密码填 `password`，或本地私钥路径填 `key` 并清空 `password`（二选一），按需填 `key_passphrase` / `known_hosts`。保存后只把本地路径告诉助手，通过标准输入读取；不要把密码或私钥口令贴到聊天里，也不要把填写后的文件提交到仓库。未知主机指纹须由用户独立核实。
- **本机与路径纪律**：默认运行位置是用户确认的服务器，绝不因为当前会话工作目录在桌面或某个项目文件夹就去搜索本机模型、WSL 或编译工具链。`$HOME`、`pwd`、旧会话、默认路径和候选列表都不是路径或创建授权。任何新目录（含中间目录、构建、输出、临时或归档目录）都需精确完整路径授权；不擅自覆盖、删除、改向或修改参考运行和共享源码。
- **按需改码、先验证再报告**：源码改动先说明文件与范围并保留基线；编译使用现场工具链并核对退出码和链接。周期 Restart 间隔不能从默认 `'End'` 或旧会话推定。缺依赖或参数有科学歧义时停下询问，不擅自改全局环境或重交失败作业。
- **单次提交与两阶段检查**：提交前确认脚本、资源和许可，`sbatch` 只执行一次；结果超时不明时先查队列。以提交返回时刻 `T0` 为准做 5 秒早期错误检查，确认失败立即报告；无明确阻塞时到 30 秒检查启动/运行状态，只有两次不同模拟时间戳证据才估算 ETA。跨轮次按真实时钟核实，不重复提交。
- **成功后的证据归档**：只有确认 `COMPLETED`、退出码 `0:0`、无致命错误且所需产物存在后，才在用户批准的本地位置整理修改日志、参数与哈希证据。`RUNNING`、`PENDING` 或提交回执都不作为成功日志依据。

## 运行条件、工具与许可

- 需要支持 Agent Skills 的运行环境、获准的 SSH 访问，以及服务器上的 GEOS-Chem Classic 源码或模板、可用编译器、NetCDF-Fortran/HDF5 和相应启动/调度依赖。Slurm 骨架仅适用于 Slurm。
- [ssh_exec.py](geoschem-classic-run-skill/scripts/ssh_exec.py) 为可选 Paramiko 助手。`--stdin` 读取私有登录 JSON、拒绝未知主机指纹，需本地 Python 装有 Paramiko 且服务器提供 SSH/SFTP。低层 `GC_SSH_*` 接口保留兼容；具体用法可运行 `python <skill-dir>/scripts/ssh_exec.py --help` 查看。上传助手不代替对目标文件的授权。
- **分步强度说明**：这里的“文件层面弱分步”是技能文件与提示词约束，用于减少上下文混杂和全文截断，**不是运行器层面的硬性工具拦截**。在上下文中保留的旧规则仍可能被模型忽略，关键写入和提交授权需要用户把关。
- 仓库不含已有运行目录、输入数据或实测基准，模板不保证任意版本或机制开箱即跑。

本项目当前采用 [MIT 许可证](LICENSE)。

## 文件索引

| 文件 | 作用 |
|---|---|
| [`SKILL.md`](geoschem-classic-run-skill/SKILL.md) | 精简主文件：全局硬规则、8 步顺序门禁、按需读取索引。 |
| [`step-01-connect.md`](geoschem-classic-run-skill/references/step-01-connect.md) | 第 1 步：连接服务器与登录文件交接细则。 |
| [`step-02-workspace.md`](geoschem-classic-run-skill/references/step-02-workspace.md) | 第 2 步：确认远程工作区边界与目录/创建权限。 |
| [`step-03-find-geoschem.md`](geoschem-classic-run-skill/references/step-03-find-geoschem.md) | 第 3 步：查找 GEOS-Chem 源码、数据、工具链与授权的运行脚手架。 |
| [`step-04-edit-source.md`](geoschem-classic-run-skill/references/step-04-edit-source.md) | 第 4 步：授权副本的源码修改与基线证据。 |
| [`step-05-compile.md`](geoschem-classic-run-skill/references/step-05-compile.md) | 第 5 步：编译、安装与可执行性核验。 |
| [`step-06-configure.md`](geoschem-classic-run-skill/references/step-06-configure.md) | 第 6 步：科学参数、Restart 时间、Hg 诊断与周期 Restart。 |
| [`step-07-submit.md`](geoschem-classic-run-skill/references/step-07-submit.md) | 第 7 步：Slurm 脚本核对与单次提交。 |
| [`step-08-checks.md`](geoschem-classic-run-skill/references/step-08-checks.md) | 第 8 步：任务检查、ETA、成功核验与本地修改日志。 |
| [`troubleshooting.md`](geoschem-classic-run-skill/references/troubleshooting.md) | 当前步骤出错时按需读取的排障参考，不改变步骤顺序。 |
| [`ssh_exec.py`](geoschem-classic-run-skill/scripts/ssh_exec.py) | SSH 执行与原子上传助手；`--stdin` 从标准输入读取登录 JSON。 |
| [`ssh-login.example.json`](geoschem-classic-run-skill/templates/ssh-login.example.json) | 无真实凭据的登录范例，供复制到本机私人副本后填写。 |
| [`slurm.sh.tmpl`](geoschem-classic-run-skill/templates/slurm.sh.tmpl) | 可选 Slurm 骨架，所有 `<...>` 须按现场与确认要求填写。 |

克隆仓库不会自动把它安装进 DSH 或其他运行器。安装后若拉取了仓库新版，请明确要求重新加载或更新已安装副本；开新任务时可先说明“运行远程 GEOS-Chem，先做第 1 步登录”。

## 了解 GEOS-Chem

GEOS-Chem 是国际研究团队共同开发和维护的全球三维大气化学模型，由 NASA 全球建模与同化办公室（GMAO）的 GEOS 同化气象资料驱动，用于研究大气成分的变化及其对环境和气候的影响。GEOS-Chem Classic 是该模型的共享内存并行版本，适合在单节点上运行。以下为 GEOS-Chem 官方网站和文档，具体版本与运行方法请查阅[官方文档](https://geos-chem.readthedocs.io/en/stable/)。

- [GEOS-Chem 官方网站](https://geoschem.github.io/)
- [GEOS-Chem 模型概览](https://geoschem.github.io/overview.html)
- [GEOS-Chem Classic 官方文档](https://geos-chem.readthedocs.io/en/stable/)
- [GCHP 官方文档](https://gchp.readthedocs.io/)
- [GEOS-Chem Classic 源代码仓库](https://github.com/geoschem/GCClassic)

---

<a id="english"></a>

**中文** | **[English](#english)**

# GEOS-Chem Classic Cluster Run Skill

A general-purpose AI skill for **GEOS-Chem Classic (GCClassic)** that runs by default on the SSH server confirmed by the user. It organizes a simulation into eight strictly ordered steps: **1 connect to the server → 2 confirm the workspace → 3 find GEOS-Chem → 4 modify source code → 5 compile → 6 configure parameters → 7 submit the job → 8 check the task**.

It is not a one-click launcher and bundles no model source code, input data, real credentials or fixed scientific settings. It supplies a compact gated main file, eight step-detail files, a login template, an SSH helper, troubleshooting reference and a Slurm skeleton.

## Workflow and on-demand file loading

This skill uses **file-level weak stepwise loading**. [SKILL.md](geoschem-classic-run-skill/SKILL.md) keeps only global safety rules, step order and the step index (about 9 KB, avoiding oversized-result truncation). Detailed procedures live in separate `references/step-0N-*.md` files.

- **Read only the current step file at step entry:** use the `read` tool on that step's file. Reading with `read` is not subject to middle truncation of large tool results. Do not preload later step files, re-invoke the `skill` tool, or substitute remembered text from an older task.
- **Confirm the previous step before executing the next:** while a previous step's completion gate is unmet or unconfirmed, do not read the next step file or execute the next step's commands, edits or writes. After each step's execution, report `当前步骤：N/8 <step>` and verified evidence, explain **what the next step will do** (concrete actions and what user confirmation it needs), then pause for the user to confirm completion or say to continue.
- **Troubleshooting never reorders the workflow:** read [troubleshooting.md](geoschem-classic-run-skill/references/troubleshooting.md) with `read` (optionally by line range) only when a concrete error occurs in the current step.

| Step | Step file | Scope of this step | Completion gate (then read the next step file after confirmation) |
|---|---|---|---|
| **1. Connect to the server** | [step-01-connect.md](geoschem-classic-run-skill/references/step-01-connect.md) | Ask server and SSH login method in one prompt; optional private login-file handoff; connect and immediately run remote `pwd; ls` to return the login path and raw `ls` output. No local environment or model search. | Login path and full `ls` output returned, server identity confirmed, nothing local searched, workspace not preselected; user confirms. |
| **2. Confirm the workspace** | [step-02-workspace.md](geoschem-classic-run-skill/references/step-02-workspace.md) | One question at a time for workspace and target directory. Accepts absolute/relative paths, directory names, list indices or vague descriptions; agent resolves or matches candidates read-only on the server and shows the full path. Zero writes and no GEOS-Chem search here. | User expressed intent in any form and explicitly confirmed the agent-resolved full paths for workspace boundary, target directory and (if new) creation permission (a simple "yes / #N" suffices). |
| **3. Find GEOS-Chem** | [step-03-find-geoschem.md](geoschem-classic-run-skill/references/step-03-find-geoschem.md) | Search only the confirmed remote scope for Classic sources, data, reference runs, toolchain and scheduler. Run `createRunDir.sh` only for an explicitly approved path. | Exact source/data/toolchain paths and run directory verified and reported; no source edit or compile. |
| **4. Modify source code** | [step-04-edit-source.md](geoschem-classic-run-skill/references/step-04-edit-source.md) | Edit only an explicitly authorized isolated source copy with before/after evidence; or record zero edits when none are needed. | Source state settled (verified edits or confirmed zero-edit state) and confirmed by the user. |
| **5. Compile** | [step-05-compile.md](geoschem-classic-run-skill/references/step-05-compile.md) | In an authorized independent build directory, verify compilers/libraries, configure, compile, install, and check executable/linkage. | Exit codes, executable bit and `ldd` checks pass; user confirms moving to parameter setup. |
| **6. Configure parameters** | [step-06-configure.md](geoschem-classic-run-skill/references/step-06-configure.md) | Set and read back mechanism, meteorology (including fixed-year met mechanism checks), dates, HEMCO/Restart, diagnostics and periodic Restart. | Settings verified, initial Restart time matches, periodic Restart interval explicitly chosen by user, then confirmed. |
| **7. Submit the job** | [step-07-submit.md](geoschem-classic-run-skill/references/step-07-submit.md) | Check Slurm script, resources and submission permission; run `sbatch --parsable` once and record UTC anchor `T0` in the same operation. | Confirmed job ID and `T0`; unless user already asked to submit and check together, wait for user confirmation. |
| **8. Check the task** | [step-08-checks.md](geoschem-classic-run-skill/references/step-08-checks.md) | Run the 5-second error check anchored to `T0`, report confirmed failures immediately, run the 30-second runtime check and measured ETA; archive evidence only after verified success. | Status reported honestly; successful-run archive written only after verified completion and an approved local destination, then presented for user confirmation. |

### Fresh-activation confirmations, one item at a time

Every new activation confirms login again, even for a previously used server. During initialization ask one unresolved item at a time: login method (step 1), then after login the workspace and target directory with creation permission (step 2). **Step 2 never forces the user to type an absolute path:** it accepts relative paths, directory names, `ls` list indices or vague descriptions. The agent resolves or matches them read-only on the server (default base: the step-1 login directory, or a user-named base), shows the resolved full path, and the user confirms with a simple reply such as "yes" or "#2". For a new directory, creation permission is granted when the user confirms the agent-shown path, but creation itself is still deferred to step 3. If the user voluntarily supplies several explicit decisions in one reply, use them without re-asking.

## Remote execution and safeguards

- **Private login-file handoff.** Save the [login example](geoschem-classic-run-skill/templates/ssh-login.example.json) as your own access-restricted local copy. Fill either `password` or a local private-key path in `key` with `password` left empty (not both); add `key_passphrase` / `known_hosts` if needed. Return only the saved local path and let the helper read it through stdin. Do not paste passwords or passphrases into chat or commit a filled copy. Independently verify an unknown host fingerprint first.
- **Local and path discipline.** The runtime is the confirmed server, never the agent host by default. Do not search local directories, WSL or toolchains just because the session's working directory sits on a desktop or in a project folder. `$HOME`, `pwd`, old sessions, defaults and candidate lists do not authorize paths or creation. Every new folder (intermediate, build, output, temp or archive) needs exact full-path permission. Never overwrite, delete, reroute or edit reference/shared source without authorization.
- **Authorized edits and verified facts.** Explain files and scope before source edits and keep baselines. Build with live toolchain paths and check exit codes and linkage. Never infer the periodic Restart interval from default `'End'` or an old session. Pause on missing dependencies or scientific ambiguity; do not silently change global software or resubmit failed jobs.
- **Submit once; two-stage checks.** Confirm the script, resources and permission, then invoke `sbatch` once. On an uncertain timeout, inspect the queue instead of resubmitting. Anchor timing to `T0` (the actual `sbatch` response time): check errors at 5 seconds and report confirmed failures immediately; when no clear blocker exists, check runtime at 30 seconds and estimate an ETA only from two distinct simulated timestamps. Across turns, measure the real clock and never replay `sbatch`.
- **Archive only after verified success.** Only after confirming `COMPLETED`, exit `0:0`, no fatal error and expected artifacts, assemble the modification log, parameters and hashes at the user-approved local destination. `RUNNING`, `PENDING` or a submission receipt is not a successful-run record.

## Requirements, tools and license

- An Agent Skills runtime, authorized SSH, and a cluster with the GEOS-Chem Classic sources or templates, a working compiler, NetCDF-Fortran/HDF5 and relevant launch/scheduler dependencies. The Slurm skeleton is Slurm-specific.
- [ssh_exec.py](geoschem-classic-run-skill/scripts/ssh_exec.py) is an optional Paramiko helper. `--stdin` reads the private login JSON and rejects unknown host fingerprints; it requires Paramiko in the Python interpreter and SSH/SFTP on the cluster. The lower-level `GC_SSH_*` interface remains supported. Run `python <skill-dir>/scripts/ssh_exec.py --help` for options. Upload capability does not replace authorization for a specific target.
- **Strength of stepwise gating.** File-level weak stepwise loading is an instruction/file convention designed to reduce context clutter and full-text truncation, **not a hard runtime tool interceptor**. Key write and submission permissions still rely on user oversight.
- The repository bundles no existing run directory, input data or benchmark results, and templates do not guarantee that every version or mechanism runs out of the box.

This repository is licensed under the [MIT License](LICENSE).

## File index

| File | Purpose |
|---|---|
| [`SKILL.md`](geoschem-classic-run-skill/SKILL.md) | Compact main file: global rules, ordered gates and on-demand reading index. |
| [`step-01-connect.md`](geoschem-classic-run-skill/references/step-01-connect.md) | Step 1: connect to the server and private login-file handoff. |
| [`step-02-workspace.md`](geoschem-classic-run-skill/references/step-02-workspace.md) | Step 2: confirm workspace boundary and directory/creation permissions. |
| [`step-03-find-geoschem.md`](geoschem-classic-run-skill/references/step-03-find-geoschem.md) | Step 3: locate GEOS-Chem source, data, toolchain and authorized run scaffold. |
| [`step-04-edit-source.md`](geoschem-classic-run-skill/references/step-04-edit-source.md) | Step 4: edit authorized source copies with baseline evidence. |
| [`step-05-compile.md`](geoschem-classic-run-skill/references/step-05-compile.md) | Step 5: compile, install and verify the executable. |
| [`step-06-configure.md`](geoschem-classic-run-skill/references/step-06-configure.md) | Step 6: scientific parameters, Restart time, Hg diagnostics and periodic Restart. |
| [`step-07-submit.md`](geoschem-classic-run-skill/references/step-07-submit.md) | Step 7: check Slurm script and submit once. |
| [`step-08-checks.md`](geoschem-classic-run-skill/references/step-08-checks.md) | Step 8: task checks, ETA, completion verification and local modification log. |
| [`troubleshooting.md`](geoschem-classic-run-skill/references/troubleshooting.md) | Diagnostic reference read on demand during a current-step error; never reorders steps. |
| [`ssh_exec.py`](geoschem-classic-run-skill/scripts/ssh_exec.py) | SSH execution and atomic upload helper; `--stdin` reads login JSON from standard input. |
| [`ssh-login.example.json`](geoschem-classic-run-skill/templates/ssh-login.example.json) | Credential-free login template for a private local copy. |
| [`slurm.sh.tmpl`](geoschem-classic-run-skill/templates/slurm.sh.tmpl) | Optional Slurm skeleton; fill every `<...>` from live and confirmed values. |

Cloning does not install this skill into DSH or another runtime. After pulling a newer repository version, explicitly ask to reload or update the installed copy. To start a run, ask for "remote GEOS-Chem, step 1 login first".

## About GEOS-Chem

GEOS-Chem is a global three-dimensional atmospheric chemistry model developed and maintained by an international research community. It is driven by GEOS assimilated meteorological data from NASA’s Global Modeling and Assimilation Office (GMAO) and is used to study changes in atmospheric composition and their effects on the environment and climate. GEOS-Chem Classic is the shared-memory version of the model, designed for single-node runs. For official information about the model and its documentation, see the links below; check the [official documentation](https://geos-chem.readthedocs.io/en/stable/) for version-specific setup and usage.

- [GEOS-Chem official website](https://geoschem.github.io/)
- [GEOS-Chem model overview](https://geoschem.github.io/overview.html)
- [GEOS-Chem Classic official documentation](https://geos-chem.readthedocs.io/en/stable/)
- [GCHP official documentation](https://gchp.readthedocs.io/)
- [GEOS-Chem Classic source code repository](https://github.com/geoschem/GCClassic)
