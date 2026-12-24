<a id="中文"></a>

**中文** | **[English](#english)**

# GEOS-Chem Classic 集群运行 Skill

一个面向 **GEOS-Chem Classic（GCClassic）**、可用于不同服务器集群的通用 AI 技能，帮助把一次模拟从 **SSH 登录、参考源码检查与必要修改、独立运行目录构建、参数配置、作业提交** 组织成有依据、可回查的工作流程。

它不是绑定某台集群的一键脚本，也不自带模型源码、输入数据或科学配置。技能提供通用流程、排障知识、SSH 辅助脚本和 Slurm 模板；服务器地址、模型环境、实验方案和作业资源都在运行时核实或确认。

## 工作流程

```text
准备连接与实验需求
        ↓
SSH 登录 → 只读探查环境和参考实验
        ↓
在新运行目录中准备源码 → 按需修改 → 编译和安装
        ↓
配置模拟、Restart、诊断字段和作业资源 → 检查脚本
        ↓
获得授权后单一提交 → 检查调度状态、日志和产物
```

### 各阶段：自动处理与所需输入

| 阶段 | Skill 可以做的工作 | 需要用户提供或确认 |
|---|---|---|
| **连接服务器** | 通过用户选择的 SSH 方式或附带助手连接；只读检查身份、工作目录和资源；检查宿主机指纹策略，不把口令或私钥复制进技能、任务文件或报告。 | SSH 主机、端口、账号、认证方式，以及私有的 SSH 凭据。主机指纹未知时，须由用户确认。 |
| **发现环境与实验方案** | 在用户授权的位置定向查找 GCClassic 源码、参考运行、可能的构建缓存、输入数据和调度器；提供机制、气象、分辨率、层数、时间范围等科学参数的检查清单，核对参考文件与现场环境。 | 工作根目录、实验目标或参考运行；机制、气象、分辨率、层数、起止日期、初始场、输出诊断等。明确要求“沿用”时，Skill 查现场而不是照抄旧会话。 |
| **源码准备与修改** | 区分要运行的新副本和原参考源码，检查实际代码、构建配置与生成文件的位置；按照已授权的具体改动做最小编辑，保留基线和证据。 | 说明要修复或定制的问题、目标新副本和修改范围；涉及共享源码、覆盖或触及已有资产时，要先明确授权。常规流程不擅自改写源码，尤其不改旧参考运行。 |
| **创建 rundir 并编译** | 运行 `createRunDir.sh`、按标签逐项选择并核对模板目录；检查编译器、NetCDF、HDF5、MPI/OpenMP，在新 build 中配置、编译、安装，再检查 `gcclassic` 的可执行性和动态库。 | 新运行目录名和父目录、所需模板选项、可用的工具链或共享参考 build；确认哪些源码是新建副本，哪些原资产必须保留。在新建或隔离的源码副本中按已授权改动编译；缺库或编译失败时报告证据，不自行改全局环境。 |
| **配置模拟与输出** | 阅读并校验配置；设置实验参数、初始 Restart 来源与时间对齐、诊断集合、周期 Restart 的 `.frequency` / `.duration`，以及已经授权的新副本改动。 | 具体实验设置、初始 restart 来源、所需诊断、自定义源码依赖的字段和周期 Restart 间隔。**是否周期性写出 Restart 必须由用户选择**，即使其他参数沿用也一样。 |
| **准备与提交作业** | 根据现场分区和用户资源要求生成或填充 Slurm 脚本，检查语法、路径和资源；获得授权后只调用一次 `sbatch`；检查 PENDING、RUNNING、COMPLETED 或失败证据。 | 作业名、分区、节点/任务/核数、时长、可选的内存或节点约束，以及是否用 OpenMP 或 MPI；**实际提交需要单独授权**。超时或输出不明时先查队列，不自动重交。 |
| **成功后留痕** | 在确认模拟正常结束后，按技能流程整理本地修改日志、最终参数、实际使用的源文件与运行配置的相关证据、日志和校验值，并区分推断、继承值和实际修改。 | 向用户报告成功证据、实际 Restart 周期和产物位置，并等待用户确认。RUNNING、只有启动日志或缺少真正的成功证据，不等于成功；失败和仍在运行的任务不会写成成功日志。 |

**概括来说：** 需要自动化的步骤是定向检查、配置核对、构建和调度操作、状态复查；需要人来决定的是实验目的、科学设置、源码改动的边界和作业资源。Skill 可以把这些决策落实到具体步骤，但不能替用户确定研究方案。

## 你要给 Skill 哪些信息？

不必一次填满整张表；可以从目标、现有参考和可用环境开始，由 Skill 结合现场补充，再对未确定项提问。

### 服务器与登录信息

- SSH 主机、端口、账号、登录认证方式，以及本次任务可用的凭据。
- 能访问的源码/数据/实验根目录，或已有参考运行的位置。
- 若使用附带的 SSH 助手并遇到新主机，需要先确认主机指纹。不要提交真实密码、私钥或令牌到本仓库。

### 实验方案与参数

- 机制、气象场、分辨率、层数、起止日期，以及是否需要 spin-up 或续跑。
- 初始 Restart 的来源和期望起始时刻、所需诊断输出、周期 Restart 写出间隔。
- 如果从已有模拟派生，说明要沿用什么、要改什么。Skill 会查参考文件和服务器当前环境；若仍无法唯一确定、版本不支持或有科学影响，会询问。

### 源码改动、编译与资源

- 如果有自定义源码，给出目标文件或问题、改动范围和在哪个新目录中操作；需要时提供可核验的参考或日志。
- 编译如果沿用现场工具链，Skill 会查实际路径；遇到缺失依赖、不兼容编译器/MPI 或真正构建错误时，先报告阻塞原因。
- 给出作业名和资源要求；需要直接启动器、特殊内存或节点限制时一并说明。最终脚本与提交操作在执行前检查。

## 技能文件与使用

| 路径 | 作用 |
|---|---|
| [`geoschem-classic-run-skill/SKILL.md`](geoschem-classic-run-skill/SKILL.md) | 技能本体：按话题加载、任务阶段、交互约束和成功验收。 |
| [`geoschem-classic-run-skill/references/troubleshooting.md`](geoschem-classic-run-skill/references/troubleshooting.md) | 排障参考：认证、目录、CMake/NetCDF、Restart、Hg 自定义诊断、Slurm。 |
| [`geoschem-classic-run-skill/scripts/ssh_exec.py`](geoschem-classic-run-skill/scripts/ssh_exec.py) | 可选的 Paramiko SSH 执行与原子上传助手；仅从 `GC_SSH_*` 读取连接设置。 |
| [`geoschem-classic-run-skill/templates/slurm.sh.tmpl`](geoschem-classic-run-skill/templates/slurm.sh.tmpl) | 可选的 Slurm 骨架，`<...>` 均需要根据现场或用户要求填写。 |

可使用 `git` 把本仓库下载到本机；让已安装的技能运行器加载其中的技能目录，并在开始新任务时明确指定技能或提及它。**克隆仓库不等于已为 DSH 或其他代理安装技能，也不代表模型、数据或集群环境已经就绪。**

首次使用可这样描述任务：

> 用我本地安装的 `geoschem-classic-run-skill`，在这台集群新建一个独立的 GEOS-Chem Classic 模拟：____________（填写机制、气象、分辨率、层数、起止日期等）。服务器登录信息我会另行提供；先检查参考运行和可用环境，暂时不要提交作业。

后续调整可只描述本次变化：

> 沿用刚才的实验设置，但按服务器现状重新核对；周期 Restart 改为 ____________，独立新目录名改为 ____________。先检查源码和构建条件，确认前不要修改旧运行。

如果安装后从仓库拉取了新版本，可明确要求重新加载或更新安装副本；本说明不会自动覆盖已有本地安装。

## 使用的边界

- **不是全自动黑箱**：技能由模型按任务使用，不是独立调度系统。科学参数、私有凭据、实验选择和提交授权不能由技能自动补齐。
- **不限于某个集群或预置配置**：只把真实的运行期发现用于当前实验；其他版本的菜单编号、模块名、库路径、分区或作业设置都可能不同。Restart 时间算符等设置以现场源码/解析行为为准。
- **不改变已有资产或重复副作用**：默认创建新的独立运行；修改源码、覆盖文件、重交失败作业等需要针对具体对象授权。发现实际阻塞或含义不明的配置时先停下说明。
- **先检查，再报告**：提交回执、运行中日志和完成产物是不同证据。Skill 会区分排队、运行、失败与成功，并在成功验收后才归档变更证据。

## 运行条件与许可

- 需要能加载 Agent Skill 的运行环境，以及按任务使用的授权 SSH 访问；集群端需要 GEOS-Chem Classic 源码/模板、可用的 compiler、NetCDF-Fortran、HDF5 和相应启动依赖，以及目标调度系统。Slurm 模板针对 Slurm；其他调度器不能直接套用。
- `ssh_exec.py` 是可选助手：使用前须确认解释器已安装 Paramiko，并在集群侧具备相应 SSH/SFTP 能力。可在用户明确要求检查时运行 `python <技能目录>/scripts/ssh_exec.py --help`；它不会填入真实连接设置。脚本的原子上传是通用文件助手，不替代用户授权。
- 本技能不附带已有运行目录、数据或实测分数，也不能凭静态模板保证某个机制或版本一定可以运行。先以环境的版本、依赖和实际构建结果为准。

本项目当前采用 [MIT 许可证](LICENSE)。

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

A general-purpose AI skill for **GEOS-Chem Classic (GCClassic)** that can be used on different server clusters. It helps organize a simulation from **SSH login and reference-source inspection through any necessary code edits, isolated run-directory setup and compilation, configuration and job submission** into a traceable workflow.

It is not a one-click script tied to one cluster, and it does not bundle model source code, input data or scientific settings. The skill supplies a general workflow, troubleshooting guidance, an optional SSH helper and a Slurm template. Server addresses, model environment, experiment settings and job resources are checked or confirmed at run time.

## Workflow

```text
Prepare connection details and experiment requirements
        ↓
SSH login → read-only discovery of the environment and reference runs
        ↓
Prepare the source code in the new run → make only authorized edits → compile and install
        ↓
Configure the simulation, Restarts, diagnostic fields and job resources → check the script
        ↓
Authorize one job submission → check scheduler state, logs and outputs
```

### What the skill can do and what you need to provide

| Stage | What the skill can do | What you need to provide or confirm |
|---|---|---|
| **Connect to the server** | Use your chosen SSH method or the bundled helper; read-only checks of identity, working directory and resources. Check host-key policy without copying passwords or private keys into skill files, task files or reports. | SSH host, port, account, authentication method and private credentials for this task. Confirm an unknown host fingerprint. |
| **Discover the environment and experiment** | Search only authorized locations for GCClassic sources, reference runs, possible build caches, input data and the scheduler. Provide a checklist of scientific settings such as mechanism, meteorology, resolution, levels and dates, and check reference files against the live environment. | A working root, experiment target or reference run; mechanism, meteorology, resolution, levels, dates, initial conditions and diagnostic outputs. When asked to reuse settings, inspect the current reference rather than copying an old conversation. |
| **Prepare and modify source code** | Identify the source copy to be compiled and its baseline. Inspect real code, build configuration and generated-file locations. Make the smallest edit that implements an authorized change and retain the baseline and evidence. | The problem or customization, target source copy and scope of edits. Changes to shared code, existing assets or references require explicit authorization. The routine workflow never edits reference source by default, especially a prior run. |
| **Create a run directory and compile** | Run `createRunDir.sh`, choose options by their displayed labels and check the template. Inspect compilers, NetCDF, HDF5 and MPI/OpenMP; configure, compile and install in a new `build`; check the `gcclassic` executable and runtime libraries. | A new run-directory name and parent, required template options and available toolchain or a reference build. Confirm which code will be a fresh or isolated copy and which assets must remain untouched. Build any authorized changes in that copy; report missing dependencies or build failures instead of changing global software silently. |
| **Configure the simulation and outputs** | Read and validate the configuration. Set experiment parameters, the initial Restart source and time alignment, diagnostic collections, `.frequency` and `.duration` for periodic Restart output, and authorized edits to the new copy. | Specific experiment settings, initial restart source, desired diagnostics, fields required by custom code, and a Restart write interval. **You must choose whether to write periodic Restarts**, even if you inherit other settings. |
| **Prepare and submit the job** | Generate or populate a Slurm script using the live partition and your resource requirements; check syntax, paths and resources. After authorization, invoke `sbatch` once and inspect evidence for PENDING, RUNNING, COMPLETED or a failure. | Job name, partition, nodes/tasks/CPUs, duration, optional memory or node constraints, and whether to use OpenMP or MPI. **Actual submission requires separate authorization.** If the outcome is unclear, check the queue and do not resubmit automatically. |
| **Record evidence after success** | Once a normally completed run is verified, prepare a local modification log, final parameters, relevant evidence for the source code actually used and run configuration, logs and checksums. Distinguish inference, inherited settings and edits actually made. | Review the success evidence, effective Restart interval and artifact location; then confirm the record. RUNNING, startup messages or missing proof of normal completion do not establish success. Failed or still-running jobs are not archived as successful runs. |

**In short:** the skill handles targeted inspection, configuration checks, build and scheduling operations and follow-up verification within the agreed scope. You decide the scientific objective, experiment settings, boundaries for code changes and job resources. The skill helps implement those decisions but cannot choose your research plan for you.

## What information do you need to provide?

You do not need to fill in every field at once. Start with the objective, an existing reference if available and the environment you can use; the skill can combine that with live inspection and ask about what remains unclear.

### Server and login

- SSH host, port, account, authentication method and credentials available to this task.
- The accessible source, data and experiment root directories, or an existing reference run.
- If the optional SSH helper encounters a new host, confirm its fingerprint first. Never commit real passwords, private keys or tokens to this repository.

### Experiment and scientific settings

- Mechanism, meteorology, resolution, vertical levels, start and end times, and whether spin-up or continuation is needed.
- Initial Restart source and intended start time, required diagnostics, and the periodic Restart write interval.
- When deriving an experiment from another run, specify what should be reused and what should change. The skill checks reference files and the current cluster; it asks when a choice cannot be established, is unsupported by the installed version or has scientific implications.

### Code changes, compilation and resources

- For a customization, identify the files or issue, the scope of the change and the new directory in which it should be made. Supply a verifiable reference or log where needed.
- If reusing the cluster's toolchain, the skill inspects the actual paths. Missing dependencies, incompatible compilers/MPI or genuine build errors are reported before proceeding.
- Provide the job name and resource requirements. Mention a particular launcher, memory allocation or node constraint if required. Review the script and authorization before submission.

## Skill files and usage

| Path | Purpose |
|---|---|
| [`geoschem-classic-run-skill/SKILL.md`](geoschem-classic-run-skill/SKILL.md) | Skill instructions: topic-based loading, phases, interaction constraints and acceptance checks. |
| [`geoschem-classic-run-skill/references/troubleshooting.md`](geoschem-classic-run-skill/references/troubleshooting.md) | Troubleshooting: authentication, directory setup, CMake/NetCDF, Restart, custom Hg diagnostics and Slurm. |
| [`geoschem-classic-run-skill/scripts/ssh_exec.py`](geoschem-classic-run-skill/scripts/ssh_exec.py) | Optional Paramiko SSH execution and atomic-upload helper; reads connection settings only from `GC_SSH_*`. |
| [`geoschem-classic-run-skill/templates/slurm.sh.tmpl`](geoschem-classic-run-skill/templates/slurm.sh.tmpl) | Optional Slurm skeleton; fill every `<...>` placeholder from the live environment or your requirements. |

Get the repository with `git`, then load its skill directory through a supported skill runner and name the skill when starting a new task. **Cloning this repository does not install the skill in DSH or another agent runtime, and neither the model, data nor the cluster environment is provisioned by cloning it.**

Example opening request (replace the bracketed fields and add any settings you already know):

> Use my locally installed `geoschem-classic-run-skill` to prepare a new, isolated GEOS-Chem Classic simulation on this cluster: [mechanism, meteorology, resolution, levels, dates, etc.]. I will provide the server login separately. Inspect the reference run and available environment first; do not submit the job yet.

For a follow-up, describe only the changes:

> Recheck the settings against the current server, while keeping the rest of the experiment as before. Change periodic Restarts to [interval] and use [new directory name] for the separate run. Check the source and build requirements first and do not change the previous run before confirmation.

If you pull a newer repository version after installation, explicitly ask the agent to reload or update the installed copy. This repository does not automatically replace local installations.

## Scope and safeguards

- **Not an autonomous black box.** An AI model applies the skill to your task; it is not a standalone scheduler. Scientific decisions, private credentials, experiment choices and submission authorization still come from you.
- **Not tied to a single cluster or preset.** Live findings apply to the current experiment. Version-specific menu numbers, module names, library paths, partitions and job settings can differ. Check settings such as Restart time operators against live source code and parsing behavior.
- **Preserve existing assets and avoid duplicate effects.** Start a new isolated run by default. Editing code, replacing files or resubmitting a failed job requires authorization for that specific action. Stop and explain genuine blockers or ambiguous settings.
- **Check before reporting.** A submission receipt, runtime logs and completion artifacts are different kinds of evidence. The skill distinguishes queued, running, failed and successful jobs, and archives change evidence only after success checks pass.

## Requirements and license

- A runtime that can load Agent Skills, plus authorized SSH access for the task. The cluster needs the GEOS-Chem Classic source or templates, a working compiler, NetCDF-Fortran, HDF5 and the relevant launch dependencies, as well as the scheduler in use. The Slurm template is Slurm-specific and cannot be copied directly to a different scheduler.
- The SSH helper is optional. Confirm that its Python environment has Paramiko and that the cluster offers the required SSH/SFTP services. To inspect its options explicitly, run `python <skill-dir>/scripts/ssh_exec.py --help`. It does not fill in real connection settings, and its generic atomic upload does not replace user authorization.
- The repository does not include an existing run directory, data or benchmark results. A static template does not guarantee that a mechanism or model version can run. Check the environment's versions, dependencies and actual build results first.

This repository is currently licensed under the [MIT License](LICENSE).

## About GEOS-Chem

GEOS-Chem is a global three-dimensional atmospheric chemistry model developed and maintained by an international research community. It is driven by GEOS assimilated meteorological data from NASA’s Global Modeling and Assimilation Office (GMAO) and is used to study changes in atmospheric composition and their effects on the environment and climate. GEOS-Chem Classic is the shared-memory version of the model, designed for single-node runs. For official information about the model and its documentation, see the links below; check the [official documentation](https://geos-chem.readthedocs.io/en/stable/) for version-specific setup and usage.

- [GEOS-Chem official website](https://geoschem.github.io/)
- [GEOS-Chem model overview](https://geoschem.github.io/overview.html)
- [GEOS-Chem Classic official documentation](https://geos-chem.readthedocs.io/en/stable/)
- [GCHP official documentation](https://gchp.readthedocs.io/)
- [GEOS-Chem Classic source code repository](https://github.com/geoschem/GCClassic)
