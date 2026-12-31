# Step 5/7 — 编译 (Compile)

> 文件定位：本文件只服务第 5 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 3 步方案研判与第 4 步收尾已完成并获用户确认：若方案确实需要改源码，则第 4 步已实际完成获授权修改并确认了新建 `createRunDir` 的完整目标路径与创建许可（实际改源码后不得使用已有 rundir）；若方案无需改源码，则第 4 步已按规则跳过并记录 0 处源码改动，且已在第 3 步末确认运行目录方式（`createRunDir` 或已有 rundir）与完整路径。用户已同意进入第 5 步。

## 本步细则

本步先在编译前落实第 3/4 步已确认的运行目录，并向用户确认第 3 步实施表中**分配给第 5 步**的需求及具体选项/动作，得到本步明确确认后执行；随后编译和安装。本步不改 `geoschem_config.yml`、`HISTORY.rc` 或 `HEMCO_Config.rc` 的运行科学参数（第 6 步）。

### 快速路径（先按此执行）

1. 先在本步重述并确认归第 5 步的模板/构建项；`createRunDir.sh` 的所有菜单选项仍须逐项明确确认，已确认值直接沿用。
2. 先落实运行目录，再编译；新建脚本可能需要交互/PTY，不把它并入无人值守批处理。默认 `make -j16`，按现场内存/规则可降低。
3. 编译前后的独立只读核对（源码链接、路径存在/权限、CMake cache/NetCDF、模块、产物/`ldd`）合并为一次 SSH 调用；用第 3 步环境记忆中的工具链提示加速候选查找，但仍按现场实际值核实。
4. 最后记简短摘要与结构化选择，并读回产物/退出状态。

**按启动方案实施表执行**：如果用户启动时已给出方案，第 3 步已研判并列出归第 5 步的项（如机制/气象/分辨率/层数等 createRunDir 模板选择及构建设置）。在本步开始操作前，把每个归本步的需求对应到**具体将执行的动作/选项**展示给用户并等待确认（见下 createRunDir 选项清单）；参数配置项留到第 6 步在该步确认，不在本步改配置文件。即使某项最初在方案里已提到，也要在本步按实际模板/菜单标签落地并确认后执行。若发现某需求无法通过本步模板/参数/构建选项实现、可能需要源码修改，立即暂停，不在此改源码，返回第 3 步重新研判，必要时按第 4 步规则另行确认。

**进入分支前硬性自检**：若第 4 步有**任何实际源码机制改动**（≥1 处），**禁止走已有 rundir 分支**（也不允许通过改 `CodeDir` 链接把已有 rundir 拿来复用）。如果此时用户指定的是已有 rundir，立即停下说明“本次修改了源代码机制，不能使用已有 rundir，必须改用 `createRunDir` 新建”，回到第 4 步补充确认新建完整路径后再来。只有第 3 步已确认方案无需改源码、第 4 步已记录跳过（全程 **0 处源码改动**）时，才允许走下面 B 的“已有 rundir”分支（该分支的目录方式/路径已按第 3 步无源码修改分支确认）。

### 1. 编译前准备运行目录（按第 3/4 步用户已确认的方式与路径执行）

#### A. 用户选择 `createRunDir`（用 `createRunDir.sh` 新建）

- 再次核对第 3/4 步获用户批准创建的**精确服务器完整目标路径**，并在远程检查目标路径**尚不存在**（如 `test ! -e '<目标完整路径>'`）；若已存在，停下报告并请用户另选路径，绝不覆盖或重建。
- 选择运行 `createRunDir.sh` 的位置：若第 4 步改过机制源码，**优先在改过机制的源码副本目录**（`MODIFIED_SRC_DIR`，先核实其中有 `run/GCClassic/createRunDir.sh`）中运行，使模板来源与目标源码一致；若该副本没有可用的 `createRunDir.sh`，可用第 3 步确认的脚本创建，但必须按下文确保新运行目录的 `CodeDir` 指向 `MODIFIED_SRC_DIR`（任何新目录内链接修正先经用户明确确认）。若源码 0 改动，则在第 3 步确认的 Classic 源码目录中运行。
- **运行前必须向用户确认脚本会询问的所有选项，不得未经确认自动套用默认值。** 用当前语言把拟选值列成清单交用户确认。典型 GEOS-Chem Classic 的常用建议默认如下——它们只是建议默认，**不是替用户选定**；必须在本步得到用户明确确认（如“按以上选项/按默认，确认”）后才采用。即使某些值在启动方案中已经给出，也要在本步按实际菜单标签映射成具体执行清单并取得确认；已明确的值不重新讨论，但不能跳过本步的执行确认：

  | 选择项 | 常用建议默认（仅建议） | 确认要求 |
  |---|---|---|
  | 机制（Mechanism） | 本次实验已确认的目标机制（如 Hg；技能不预设默认机制） | 必须来自用户确认要模拟的机制；尚未确定则先问清。 |
  | 气象场（Meteorology） | **MERRA-2**（菜单可能显示 `MERRA2` / `MERRA-2`） | 向用户提议默认 MERRA-2；用户明确接受才选。若选其他气象场，按用户明确选择。 |
  | 网格分辨率（Resolution） | **2°×2.5°**（2.0°×2.5°，菜单可能显示 `2.0 x 2.5`） | 向用户提议默认 2°×2.5°；用户明确接受才选。其他分辨率按用户明示选择。 |
  | 垂直层数（Vertical levels） | **47 层**（菜单可能显示 `47` / `47 levels`） | 向用户提议默认 47 层；用户明确接受才选。其他层数按用户明示选择。 |
  | 父目录与新运行目录名 | 第 3 步（无源码修改分支）或第 4 步已确认的父目录与新目录名 | 直接沿用已确认路径，不另行自选。 |
  | Git tracking | **`n`（不启用 Git 跟踪）** | 随清单请用户确认；用户要求 `y` 跟踪时按其明示选择。 |

  确认话术示例（用户用中文时）：«即将运行 `createRunDir.sh` 新建 `<完整路径>`。请确认以下选项：机制 `<机制>`；气象场 MERRA-2（常用默认，是否采用？）；分辨率 2°×2.5°（常用默认，是否采用？）；垂直层数 47 层（常用默认，是否采用？）；Git tracking `n`。如无不同意见请回复“确认/按以上选项”，如需修改请指出对应项。» 即使这些值在启动方案中已明确给出（或已说“按默认”），也要在本步按当前模板/实际菜单标签映射成具体执行清单展示给用户，并等用户明确回复“确认/按以上选项”后才运行脚本；用户未回答或仅说“继续”不视为确认本步执行选项。
- 得到确认后，通过远程交互方式（必要时 PTY）运行 `createRunDir.sh`，逐项读取屏幕提示。**不要盲猜或回放旧菜单编号**，按当前屏幕实际显示的标签选择一个已确认的值（机制、气象场、网格分辨率、垂直层数、第 3/4 步确认的父目录、获准新建且不存在的运行目录名、Git tracking）。若屏幕未出现用户要的选项、标签不确定、默认所需数据不可用或出现清单外的新选择（例如额外模板/重启选项），立即暂停并向用户报告屏幕实际选项、请其重新确认；禁止静默改选其他值或凭编号乱选。
- 只创建第 3/4 步已获批准的路径及该模板在所选配置下正常生成的目录结构。若交互提示要求填写尚未授权的额外父目录或输出路径，停下向用户展示完整路径并单独取得许可后再继续。遇到意外提示或非零退出码立即停止，不覆盖已有目录、不在原处重跑。
- 跑完后核对退出码为 0，检查新运行目录已生成、确认关键文件存在（如 `geoschem_config.yml`、`HISTORY.rc`、`HEMCO_Config.rc`），并检查生成结果与用户已确认的机制、气象场（默认 MERRA-2 如获确认）、网格分辨率（默认 2°×2.5° 如获确认）、垂直层数（默认 47 层如获确认）一致；如脚本实际生成结果与确认值不符，停下向用户报告，不得直接继续编译。并用 `readlink -f` 核实 `CodeDir` 实际指向：若本次改过源码机制（存在 `MODIFIED_SRC_DIR`），必须核实新运行目录 `CodeDir` 解析结果就是 `MODIFIED_SRC_DIR`（`readlink -f` 比对）；若不一致，停下向用户说明两者完整路径，只有取得用户明确授权后才可在**这个新建的运行目录内**把 `CodeDir` 改指 `MODIFIED_SRC_DIR` 并复查，绝不直接用未改源码编译。若源码 0 改动，也确认 `CodeDir` 指向用户预期的源码目录，不一致时先问清楚。

#### B. 用户选择“直接使用已有 rundir”（仅限第 4 步已跳过、全程 0 处源码改动）

- 再次确认第 3 步已判定无需改源码且第 4 步确实记录为跳过（0 处源码内容改动）；若有源码改动，按上面硬性自检停下，不得继续。
- 不运行 `createRunDir.sh`。只读核对该已有 rundir 存在、权限符合要求，确认关键模板/配置文件是否存在。
- 用 `readlink -f` 核实 `CodeDir` 指向的真实源码目录：必须指向第 4 步确认要编译的源码副本。由于此分支仅限 0 处源码改动，源码本身未变；若 `CodeDir` 指向的目录与用户预期版本不符，**暂停编译**并向用户说明实际链接目标，请用户选择换另一个 rundir，或在 0 改动前提下经明确授权后调整链接。绝不静默改链接或编译与第 4 步确认不一致的源码。

#### 通用检查

把 `$RUN_DIR` 设为上述已核实/创建的运行目录完整绝对路径，解析 `CodeDir` 真实路径并记录它是否为共享目录。检查本步使用的 `$RUN_DIR/build` 目录：若它需要新建而未在已批准的结构/权限内，先展示完整路径并单独取得用户简单确认，不要通过 `cmake` 或脚本隐式创建未授权文件夹。

### 2. 编译与安装

Use the new run's independent `build` and verified environment. Read relevant `CMakeCache.txt`/loaded modules; ensure actual libraries match compiler/ABI and NetCDF-Fortran/HDF5 prerequisites. Stale caches can bind an unintended Conda NetCDF even when the requested prefix was supplied. Confirm `Found NetCDF:` in configure output and cache paths; do not stop at “configuration succeeded”.

Typical command for this workflow's GEOS-Chem 14.1.1 environment after discovering exact values (not site defaults); **parallel compilation defaults to 16 jobs (`make -j16`) to reduce server load** — lower it if memory is limited or the site requires, or use a different count only if the user explicitly requests it:

```bash
cd "$RUN_DIR/build"
cmake ../CodeDir -DRUNDIR=.. -DMECH=<MECH> \
  -DCMAKE_PREFIX_PATH="<NETCDF_PREFIX>;<HDF5_PREFIX>"
make -j16
make install
```

- 编译并行默认 `make -j16`（减轻服务器占用；内存不足时降低）。这是构建并发数，不等同于第7步模型运行的默认16核资源预算。`<MECH>` 必须与第 3 步源码模板和本实验目标机制一致；若第 4 步修改了与机制相关的源码（如自定义 KPP 机制或源文件中的机制逻辑），确认 CMake 使用的源码树（`../CodeDir` 解析目标）就是包含这些修改的源码副本。
- Verify real compiler/options/MPI-OpenMP configuration from the live cache/reference; match requested mechanism and new `RUNDIR`. Check fresh build state/messages, **each** command's exit status and last errors, save logs in the new build. A tool timeout or disconnect is not proof of termination; inspect running processes before retrying. Only clean a proven newly created run's own build and only within authorized cleanup scope. Never clean source/reference/root or alter unrelated caches. If needed ask for missing libraries/compiler; never install globally without consent.
- Check installed `gcclassic` is executable and linked; `ldd ./gcclassic` has no `not found` (no output for a static binary is not a failure). Confirm relevant cache/build metadata. Never run the full scientific simulation interactively outside the scheduler as a build test.
- **批量只读核对：** 在运行目录/编译阶段前后，把彼此独立的只读检查（`readlink -f CodeDir`、关键模板存在性、工具链/module、`CMakeCache.txt` 的 NetCDF/HDF5 项、产物权限与 `ldd`）合并到一次 SSH 只读调用，用标签与退出码区分；不要一个文件/一个检查开一次连接。交互式 `createRunDir.sh` 和可能改变状态的命令必须单独处理、逐阶段确认退出状态。
- 成功核实实际工具链/模块（以及已知的调度分区）后，如与本地环境记忆不同，可通过 `run_memory.py update-environment` 更新已验证的非秘密字段，并在日志简要记录结果；不写凭据。

这里的 `-DMECH` 等仅是生成可执行文件所需的编译参数；`geoschem_config.yml`、`HISTORY.rc`、`HEMCO_Config.rc` 等运行科学参数的配置属于第 6 步，本步不要提前改或提交作业。

### 运行日志：简单摘要与结构化选择

在本步执行过程中和完成前，按主管规则向**本次对话本地文件夹**中的单一 `modification-log-<run-id>.md` 追加（非服务器；详见第 7 步记录格式），只写摘要和选择结果，不得等编译或运行成功后才补记：
- **结构化决策结果**：把 `createRunDir.sh` 最终采用的机制、气象场、分辨率、垂直层数、父目录/目录名、Git tracking（以及用户确认/默认依据）用决策表记录；父目录/目录名和核数等可列在一行“运行目录/参数”中，表格不要过于冗长。
- **运行目录结果**：一句话概括 `createRunDir.sh` 成功/失败、新建或复用方式、实际生成的主要目录/文件/符号链接类别与数量、`CodeDir` 实际指向；失败时记关键错误。无需逐文件哈希或完整交互过程。
- **脚本/模板改动**：若手工创建或修改了 Slurm 脚本/构建脚本等代码，按“源码/代码修改”结构记录文件、总行数、改动行数/行号、具体改动内容、简短目的；仅改配置值用“其他改动”摘要旧值→新值。未改动写“0 处手动改动”。
- **已有 rundir 核对与链接**：概括只读核对结论；若用户明确授权调整 `CodeDir` 链接，在“其他改动”写清旧目标→新目标及复核结果，绝不修改已有配置。
- **编译结果**：摘要记录 CMake、`make`、`make install` 是否成功及关键退出码/错误、编译日志路径、主要产物和 `gcclassic`/`ldd` 核验结果。无需逐文件哈希或粘贴完整编译输出。

## 完成判定与交接（必须满足后才进入下一步）

- 第3步实施表中分配给第5步的每项需求已映射为具体模板/构建选项/动作，并在本步向用户展示、得到明确确认后才执行；参数配置项未在本步提前改动，未把可由配置实现的需求改成源码修改。
- 分流规则未被违反：若第 4 步有源码机制改动，本步只走了新建 `createRunDir` 分支（绝无使用已有 rundir 或改已有 rundir 链接复用的情况），且新运行目录 `CodeDir` 已核实指向包含改动的源码副本；若第 4 步已跳过（0 改动），则运行目录按第 3 步末确认的 `createRunDir` 或已有 rundir 落实并核实。运行目录来源、路径与 `CodeDir` 指向均已记录。
- CMake 配置、`make`、`make install` 各自退出码均已检查且无失败；编译日志保存在获准的新 build 目录。
- 已验证安装的 `gcclassic` 可执行且动态库解析无 `not found`，`Found NetCDF` 等缓存路径与选定工具链一致。
- 已把本步摘要、结构化选项、运行目录/链接改动、构建结果和核验结果写入单一日志并读回确认；如手工改了脚本/模板代码，已结构化记录文件、总行数、改动行数/行号、具体内容与简短目的，没有遗漏本步实际代码改动。
- 未把完整模型放到调度器外试跑，未进入第 6 步参数配置，未读取 `step-06-configure.md`（未获确认前）。向用户报告运行目录来源（新建/已有）与编译结果，等用户确认后再用 `read` 读 `references/step-06-configure.md`。

交接汇报格式（使用用户当前语言）：在回复末尾固定给出两部分——① `当前步骤：5/7 编译` 及本步已核实的证据（运行目录落实方式与路径、`CodeDir` 指向、用户确认的模板/构建选项、编译结果）和完成状态；② `下一步将要做什么`：下一步是 **6 配置参数**。它将会做：把第3步实施表中分配给第6步的需求映射为具体配置字段和动作，和你确认后读回并设置 `geoschem_config.yml` 的机制/气象/网格/日期、`HEMCO_Config.rc` 与初始 Restart 时间校准、`HISTORY.rc` 诊断与自定义 Hg 干沉降字段；单独问你并等你选择周期 Restart 写出间隔。 需要你确认或提供：确认或补充科学参数（含气象固定年份需求等），明确回复周期 Restart 间隔的选择，并确认最终参数汇总。 在你确认或明确回复“继续/下一步”之前，我不会读取下一步文件，也不会执行上述动作。 若本步尚未完成（例如运行目录准备或编译遇到问题），写清当前卡在哪里及需要你补充的选择，并说明解决后将执行的上述编译/下一步动作。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
