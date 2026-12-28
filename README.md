<a id="中文"></a>

**中文** | **[English](#english)**

# GEOS-Chem Classic 集群运行 Skill

面向 GEOS-Chem Classic（GCClassic）的通用 AI 技能，默认在用户指定的服务器上运行。它把连接、工作区和目录授权、源码修改与编译、配置、作业提交和检查组织成可审计的流程。

它不是一键运行脚本，不带模型源码、输入数据、个人凭据或科学配置。仓库提供登录范例、SSH 助手、工作流程、排障参考和 Slurm 骨架；登录方式、工作范围、目录和实验决策由用户确认。

## 分步工作流程

**按顺序推进，每轮只处理当前相关的一步。** 每步说明实际结果并指出下一步；在用户继续，或明确要求直接处理后面某个指定步骤之前，不提前进入下一步。这是对话流程，不保证系统弹窗或后台执行。

| 步骤 | 在已授权范围内的操作 | 结果 |
|---|---|---|
| 1. 连接服务器 | 先问服务器和 SSH 登录方式。用户可选用登录范例交接或其他允许的方式。 | 确认连接，不透露凭据；此时不搜本机模型。 |
| 2. 确认工作区 | 连接后确认远程工作边界，再确认使用已有目录，或允许创建的精确完整路径。 | 明确范围内外及目录权限；此时不搜 GEOS-Chem。 |
| 3. 查找 GEOS-Chem | 仅在已确认的目标位置查看 Classic 源码、数据和环境。 | 确切路径；运行、构建等目录仅在授权范围内建立。 |
| 4. 修改源码 | 读取相关实现，对明确授权的新副本说明要改的文件、目的和具体改动。 | 确有需要且获授权才改；保留原文、修改和验证证据。 |
| 5. 编译 | 源码状态确定后，在运行自己的构建目录核对编译器、库，再编译和安装。 | 检查退出码、链接和可执行文件；配置前先报告错误。 |
| 6. 配置参数 | 在获准运行目录设置确认的机制、气象、网格、日期、HEMCO/Restart、诊断字段和周期 Restart。 | 验证设置和启动脚本后再准备提交。 |
| 7. 提交作业 | 按用户指示核对作业名、资源和启动脚本，获准后只提交一次。 | 记录作业 ID 和提交结果；不把后续检查另起为后台任务。 |
| 8. 任务检查 | 按技能时限先做早期错误检查，确认失败即反馈；没有明确阻塞再做较后的运行检查。 | 汇报进展、错误证据或有依据的 ETA。正常完成且本地目的地获准后才归档。 |

### 远程初始化的逐项确认

远程检查、写入、编译或提交前，依序确认尚未确定的事项。通常一次只问一个。可以是单问题提示，或仅含一项的编号消息；不要把无关问题合并。用户已在本次启用或最新回复中明确回答的内容，不必重复询问。

1. **登录：** 问服务器及 SSH 登录方式。选登录范例时，给出下方模板，等用户确认填完并返回本地路径；选其他允许方式时，以单独的问题补充缺少的登录详情。不要把凭据做成自动生成的确认选项，也不要把口令列为登录方式。
2. **远程工作边界：** 登录确定后，只问本次任务的服务器绝对路径边界。需要范例时用 `<remote-work-root>` 等占位路径。允许检查一条路径不等于允许创建它；边界确认前不开始勘察。
3. **已有或新建目录：** 问使用哪个已有目录、哪些精确完整的新路径获准创建。用户仅说“新建目录”或提出名字时，展示正确完整路径，再单独确认是否允许创建。成功后归档同样遵循此规则。

每次新启用都要重新确认登录，即使之前用过同一服务器和目录；本次启用中已确认的事项可沿用。用户明确要求查看某个后序失败步骤时，从指定步骤开始，不重做无关步骤或提交作业。遇到阻塞，报告该步证据并暂停，不悄然越级。

## 远程运行与安全边界

- **先交接登录文件。** 把 [登录范例](geoschem-classic-run-skill/templates/ssh-login.example.json) 另存为本机私人副本，填写 SSH 主机、端口与账号。密码填 `password`，或填私钥本地路径 `key` 并清空 `password`；需要时填 `key_passphrase` / `known_hosts`。完成后把你的本地路径告诉 Skill，通过标准输入读取；不要把真实密码或口令贴进聊天。范例及填好的副本不是仓库内容。未知主机指纹须先独立验证；助手不主动探测本机密钥或读取 SSH agent。
- **服务器、范围和目录不能自动选定。** `$HOME`、`pwd`、旧 transcript、默认路径、连接成功和列出的候选均不代替明确确认；给路径用于检查也不等于允许创建。不可通过工具、助手或临时目录绕过授予权限。缺少子目录时，分清是已有与新建，再请求准确路径权限；已有目录存在也不自动换目标或覆盖。
- **先检查，再修改。** 对源码的改动需说明文件和范围，只改获准副本，保留基线；已有共享源码可能因构建产生变化，须确认隔离。使用现场的编译器、库、调度和配置，核对生成文件链接和退出码。缺依赖、不兼容或科学上有影响的选择先报告并询问；不自动改全局环境、删旧文件或重交失败作业。
- **配置基于实际模板和用户决定。** 核对机制、气象、分辨率、层数、日期、输入 Restart 时间和诊断字段；周期 Restart 的写出间隔由用户选择，不能从默认 `End`、继承值或旧会话推定。临时配置与最终选择要区分。
- **提交和检查分开。** 确认作业名、资源与脚本并取得提交许可后，只执行一次 `sbatch`。技能中的早期检查（提交后 5 秒）用于尽快发现明确的失败，无阻塞时再至 30 秒复查启动/进度；有实测证据才给 ETA。PENDING、RUNNING 或提交回执不代表正常完成，也不保证后台持续监视。
- **成功后的证据归档。** 核对 COMPLETED、退出 `0:0`、无致命错误、正常结束和所需产物后，在用户批准的本地归档处整理修改日志、最终设置与校验值。区分推断、继承与实际修改，请用户确认；不包含凭据或以归档为由改动已完成运行。

## 运行条件、工具与许可

- 需要能加载 Agent Skills 的运行环境、获准的 SSH 访问，以及服务器上的 GEOS-Chem Classic 源码或模板、可用的编译器、NetCDF-Fortran/HDF5、相应启动和调度依赖。Slurm 模板不能直接挪用于其他调度系统。
- `ssh_exec.py` 是可选助手：`--stdin` 读取用户填写并确认的私有 JSON，密码与私钥二选一，拒绝未知主机指纹，需要 Paramiko 和相应的 SSH/SFTP 服务。可通过 Python 运行该脚本的 `--help` 查看选项。保留低层 `GC_SSH_*` 兼容入口；信任未知主机必须由用户独立确认指纹并明确选择。上传助手不代替对目标文件的写入许可。
- 本仓库不附带已有模型运行、数据或实测基准。静态模板不能保证某个机制或版本可运行，也不能保证适用于所有本地 GT 或行业工作流。科学参数、目录与写入范围、提交许可以及真正的成功验证都不能由技能自动补齐。

本项目当前采用 [MIT 许可证](LICENSE)。

## 了解更多与文件索引

| 文件 | 作用 |
|---|---|
| [`geoschem-classic-run-skill/SKILL.md`](geoschem-classic-run-skill/SKILL.md) | 技能主体：每轮一步、新启用确认、保存证据与成功验收。 |
| [`geoschem-classic-run-skill/references/troubleshooting.md`](geoschem-classic-run-skill/references/troubleshooting.md) | 排障：登录与工作区、目录、编译、NetCDF、Restart、自定义 Hg、Slurm 和任务检查。 |
| [`geoschem-classic-run-skill/scripts/ssh_exec.py`](geoschem-classic-run-skill/scripts/ssh_exec.py) | 可选 Paramiko SSH 执行与原子上传；用标准输入读取登录 JSON，不将口令放入命令行，也不保存连接配置。 |
| [`geoschem-classic-run-skill/templates/ssh-login.example.json`](geoschem-classic-run-skill/templates/ssh-login.example.json) | 无真实凭据的登录范例，只供复制到本机私人副本并填写。 |
| [`geoschem-classic-run-skill/templates/slurm.sh.tmpl`](geoschem-classic-run-skill/templates/slurm.sh.tmpl) | 可选 Slurm 骨架；所有占位符须按现场与确认要求填写。 |

可将仓库下载到本机，让受支持的技能运行器加载其中的技能目录，并在新任务时明确指明技能。克隆不会自动安装 DSH 技能或配置模型、数据与集群。拉取新版后，需明确要求重新加载或更新已安装副本。可先用“运行 GEOS-Chem，先做连接”等自然语言请求；后续按当前步骤继续，不必一次给出服务器、路径和源代码等多阶段要求。

## 了解 GEOS-Chem

GEOS-Chem 是国际研究团队共同开发和维护的全球三维大气化学模型，由 NASA 全球建模与同化办公室（GMAO）的 GEOS 同化气象资料驱动，用于研究大气成分变化及其对环境和气候的影响。GEOS-Chem Classic 是该模型的共享内存并行版本，适合单节点运行。以下为 GEOS-Chem 的公开入口，具体版本与运行方法请查阅[官方文档](https://geos-chem.readthedocs.io/en/stable/)。

- [GEOS-Chem 官方网站](https://geoschem.github.io/)
- [GEOS-Chem 模型概览](https://geoschem.github.io/overview.html)
- [GEOS-Chem Classic 官方文档](https://geos-chem.readthedocs.io/en/stable/)
- [GCHP 官方文档](https://gchp.readthedocs.io/)
- [GEOS-Chem Classic 源代码仓库](https://github.com/geoschem/GCClassic)

---
## 了解 GEOS-Chem

GEOS-Chem 是国际研究团队共同开发和维护的全球三维大气化学模型，由 NASA 全球建模与同化办公室（GMAO）的 GEOS 同化气象资料驱动，用于研究大气成分的变化及其对环境和气候的影响。GEOS-Chem Classic 是该模型的共享内存并行版本，适合在单节点上运行。以下为 GEOS-Chem 官方网站和文档，具体版本与运行方法请查阅[官方文档](https://geos-chem.readthedocs.io/en/stable/)。

- [GEOS-Chem 官方网站](https://geoschem.github.io/)
- [GEOS-Chem 模型概览](https://geoschem.github.io/overview.html)
- [GEOS-Chem Classic 官方文档](https://geos-chem.readthedocs.io/en/stable/)
- [GCHP 官方文档](https://gchp.readthedocs.io/)
- [GEOS-Chem Classic 源代码仓库](https://github.com/geoschem/GCClassic)

<a id="english"></a>

<a id="english"></a>

**中文** | **[English](#english)**

# GEOS-Chem Classic Cluster Run Skill

A general-purpose AI skill for GEOS-Chem Classic (GCClassic) on different server clusters. The default is the server the user designates. It organizes SSH login, workspace and directory approval, source edits and compilation, configuration, job submission and checks into a reviewable workflow.

It is not a one-click model launcher and does not bundle model code, data, private credentials or scientific configuration. The repository supplies a login example, SSH helper, workflow, troubleshooting reference and Slurm skeleton. The user confirms login, scope, directories and scientific choices.

## Workflow: one relevant step per turn

**Proceed in the numbered order.** Report the actual outcome and the next step. Do not start a later step until the user proceeds, or explicitly requests a specific later step already in this order. This is a conversational workflow, not a guarantee of OS dialogs or background execution.

| Step | Work within the confirmed limits | Deliverable |
|---|---|---|
| 1. Connect to the server | First ask for the server and SSH login method. The user can choose the login-file handoff or another permitted method. | Confirm the connection without revealing secrets; do not look for local models. |
| 2. Confirm the workspace | After login, confirm the remote boundary, then an existing directory or the exact full new paths allowed to be created. | A confirmed boundary and directory permissions; no GEOS-Chem search yet. |
| 3. Locate GEOS-Chem | Inspect Classic sources, data and setup only in the confirmed remote scope. | Exact paths; establish runtime/build directories only when authorized within that scope. |
| 4. Modify source code | Read the implementation and show the proposed file(s), purpose and specific edits for an authorized new source copy. | Make edits only when needed and authorized; keep original, revised and validation evidence. |
| 5. Compile | Once the source state is settled, verify compilers and libraries in the run's own build directory, then compile and install. | Check exit codes, linkage and the actual executable; report errors before configuration. |
| 6. Configure parameters | Configure the confirmed mechanism, meteorology, grid and dates, HEMCO/Restart, diagnostics and periodic Restart in the authorized run. | Verify settings and review the launch script before submitting. |
| 7. Submit the job | Per user direction, confirm the job name, resources and launch script, then submit once when authorized. | Record the job ID and outcome; do not start delayed checks as independent background tasks. |
| 8. Check the task | Do the skill's early error check, promptly report a confirmed failure, then check runtime once no clear blocker is present. | Report progress, error evidence or a justified ETA. Archive evidence only after verified success at an approved local destination. |

### Remote-first initialization: confirm one item at a time

Before remote inspection, writing, compilation or submission, resolve pending decisions in order, normally with one question at a time. Ask as a single prompt or a numbered message with one item, rather than bundling unrelated questions. Do not repeat questions already explicitly answered in this activation or in the user's latest reply, including when several decisions arrive together.

1. **Login:** Ask which server and SSH login method to use. For the login-file handoff, give the template below, wait for the private copy to be filled and return its local path. For another permitted method, request the missing login details in a later single prompt. Never put credentials in a generated confirmation option or present secrets as login-method choices.
2. **Remote working scope:** Once login is resolved, ask for the absolute server path boundary for this run. Use a placeholder such as `<remote-work-root>` if an example is needed. Giving a path for read-only inspection is not permission to create it; do not survey before the boundary is confirmed.
3. **Existing/new directories:** Ask which existing directory to use or which exact full new paths may be created. If the user simply says “new directory” or proposes a name, show the complete intended path and separately confirm permission to create it. The post-success archive follows the same rule.

Every fresh activation confirms login again, even if the server and paths were used before. Confirmed steps may be reused within the same activation. If the user explicitly requests a later failure step, inspect that requested step without redoing unrelated work or submitting a job. If blocked, report evidence and pause at that step.

## Inputs, scope and safeguards

- **Private login-file handoff.** Save the [login template](geoschem-classic-run-skill/templates/ssh-login.example.json) as your own protected local copy. Fill host, port and account, using `password` or a local private-key path in `key` (leave the other empty); add `key_passphrase` / `known_hosts` if needed. Return the saved local path when ready, not the secrets. The profile is read through stdin. Never put credentials in chat or store them in the skill; neither the template nor a filled copy belongs in the repository. Independently verify an unknown host fingerprint before opt-in; the helper does not actively probe local keys or read the SSH agent.
- **Paths and creation are explicit decisions.** `$HOME`, `pwd`, a previous session, defaults, a successful connection, a candidate or a path for inspection do not authorize writes. Do not bypass creation permission using a tool, helper or automatic shared temporary folder. Clarify existing versus new directories and request permission for the missing exact path; do not automatically reroute to another directory. Never overwrite assets without authorization. The confirmed remote scope does not expand through validation or troubleshooting.
- **Inspect before editing.** Explain the proposed file and scope; modify only an authorized new copy and retain its baseline. Resolve the shared-source and generated-file risks before compiling in the run's build directory. Verify actual compiler and library paths, linkage and exit codes rather than borrowing a previous menu selection or environment. Report missing dependencies, incompatibilities or scientifically consequential choices; never silently change global software, delete old runs or resubmit failures.
- **Decisions stay with the user.** Establish mechanism, meteorology, resolution, levels, dates, input Restart timing and diagnostics from the live environment and user choices. Ask for the periodic Restart output interval even if other settings are inherited; neither the default `End` nor an old conversation is an answer. Keep provisional preparation separate from final choices.
- **Submit once; verification is separate.** Confirm the job name, resources and script, then obtain authorization for the single `sbatch` invocation. The skill's initial error check at 5 seconds after submission identifies confirmed failures; without a clear blocker, the later check at 30 seconds evaluates startup/progress or a measured ETA. PENDING, RUNNING or a receipt is not completion, and these checks are not a guarantee of continuous background monitoring.
- **Archive only after success.** Establish normal completion through COMPLETED, exit `0:0`, no fatal error and requested results. At the user-approved local destination, assemble a modification log, effective values and checksums, distinguishing inference and inherited choices from actual edits. Ask for user confirmation; never archive credentials or mutate the completed run to improve its record.

## Requirements, tools and license

- An Agent Skills runtime with authorized SSH access and a server with the GEOS-Chem Classic sources or templates, a usable compiler, NetCDF-Fortran/HDF5 and required launch/scheduler dependencies. The Slurm skeleton is not directly transportable to a different scheduler.
- The optional `ssh_exec.py` helper supports `--stdin` for the user-returned private profile JSON, providing either a password or a private key. It rejects unknown host fingerprints and needs Paramiko plus SSH/SFTP services on the cluster. Use Python's `--help` to inspect the helper. The lower-level `GC_SSH_*` interface remains supported; unknown-host trust requires an independently verified fingerprint and explicit opt-in. The upload helper never substitutes for authorization for a specific target.
- No existing model run, data or benchmark is bundled. Static templates cannot guarantee a working configuration or mechanism and do not cover every local GT or sector workflow. Modeling choices, directory permission, submission consent and verified success cannot be supplied automatically by the skill.

This repository is currently licensed under the [MIT License](LICENSE).

## Files and usage

| File | Purpose |
|---|---|
| [`geoschem-classic-run-skill/SKILL.md`](geoschem-classic-run-skill/SKILL.md) | Skill instructions: one step per turn, fresh-activation confirmations, evidence and acceptance checks. |
| [`geoschem-classic-run-skill/references/troubleshooting.md`](geoschem-classic-run-skill/references/troubleshooting.md) | Troubleshooting: login and workspace, directory and build issues, NetCDF, Restarts, custom Hg diagnostics, Slurm and checker steps. |
| [`geoschem-classic-run-skill/scripts/ssh_exec.py`](geoschem-classic-run-skill/scripts/ssh_exec.py) | Optional Paramiko SSH execution and atomic upload. Reads the profile JSON through stdin without putting passwords in command arguments or storing connection profiles. |
| [`geoschem-classic-run-skill/templates/ssh-login.example.json`](geoschem-classic-run-skill/templates/ssh-login.example.json) | Credential-free login template, for copying and filling privately on your machine. |
| [`geoschem-classic-run-skill/templates/slurm.sh.tmpl`](geoschem-classic-run-skill/templates/slurm.sh.tmpl) | Optional Slurm skeleton; all placeholders require live, confirmed values. |

Clone the repository and load its skill directory through a supported skill runner, naming the skill in a new task. Cloning does not install a DSH skill or provision a model, data or cluster. After pulling an update, explicitly request a reload or update of the installed copy. You can start with “Run GEOS-Chem; connect first.” and continue at the next step without supplying the entire multistage request upfront.

## About GEOS-Chem

GEOS-Chem is a global three-dimensional atmospheric chemistry model developed and maintained by an international research community. It is driven by GEOS assimilated meteorological data from NASA’s Global Modeling and Assimilation Office (GMAO) and is used to study changes in atmospheric composition and their effects on the environment and climate. GEOS-Chem Classic is the shared-memory version designed for single-node runs. See the official [documentation](https://geos-chem.readthedocs.io/en/stable/) for version-specific setup and usage.

- [GEOS-Chem official website](https://geoschem.github.io/)
- [GEOS-Chem model overview](https://geoschem.github.io/overview.html)
- [GEOS-Chem Classic official documentation](https://geos-chem.readthedocs.io/en/stable/)
- [GCHP official documentation](https://gchp.readthedocs.io/)
- [GEOS-Chem Classic source code repository](https://github.com/geoschem/GCClassic)

## About GEOS-Chem

GEOS-Chem is a global three-dimensional atmospheric chemistry model developed and maintained by an international research community. It is driven by GEOS assimilated meteorological data from NASA’s Global Modeling and Assimilation Office (GMAO) and is used to study changes in atmospheric composition and their effects on the environment and climate. GEOS-Chem Classic is the shared-memory version of the model, designed for single-node runs. For official information about the model and its documentation, see the links below; check the [official documentation](https://geos-chem.readthedocs.io/en/stable/) for version-specific setup and usage.

- [GEOS-Chem official website](https://geoschem.github.io/)
- [GEOS-Chem model overview](https://geoschem.github.io/overview.html)
- [GEOS-Chem Classic official documentation](https://geos-chem.readthedocs.io/en/stable/)
- [GCHP official documentation](https://gchp.readthedocs.io/)
- [GEOS-Chem Classic source code repository](https://github.com/geoschem/GCClassic)
