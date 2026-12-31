# Step 3/7 — 寻找 GEOS-Chem 并研判方案实施步骤

> 文件定位：本文件只服务第 3 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 2 步已完成：工作区边界（GEOS-Chem 模型位置）已由用户明确确认，或由属于当前服务器的有效本地记忆经远程只读验证后自动复用并明确告知用户；第 2 步报告后的下一步门禁已满足，获准进入本步。

## 本步细则

在本步把 `$START_DIR` 设为第 2 步确定的远程工作区边界（用户明确确认，或属于同一服务器且经只读验证的本地记忆工作区）或该边界内用户指定的参考根目录。所有搜索和读取只在这个远程范围内进行，不越界到未批准的父目录/兄弟目录，更不回到本机搜索。

### 快速路径（先按此执行）

1. 读取本次 `run_memory.py show` 已有结果中的 `environment`（若当前服务器一致且字段为本次验证过）；没有或不确定时可再次本地只读调用 `show`。
2. 将记忆中的源码根、数据根、`createRunDir.sh`、工具链/模块和调度分区/**仅作候选提示**；在一次 SSH 批量只读探测中验证存在性、版本和可用性，不能因缓存跳过核实或扩大已授权访问范围。
3. 缓存有效时不再做全树 `find`；缓存缺失/失效时才对已批准工作区做有界候选查找。使用一个复合远程命令/一次 `ssh_exec.py` 调用完成这些独立只读探测，每个检查加标记与退出码，避免逐文件/逐命令重复连接。
4. 用核实结果完成方案实施表与无改码分支的运行目录确认；只把现场已核实、非秘密的环境事实写入本地环境记忆，并在单一日志中记简短摘要与决策表。

After the user confirms the resolved remote workspace path (from step 2), read-only inspection may search only that user-confirmed root/reference and its subdirectories (not a parent or sibling that was not approved, and never a local workspace or unrestricted `/`). **First try verified environment hints** from context/memory inside that allowed scope. If a cached `source_root`, `data_root`, `create_run_dir_script` or reference run is present, include only fast existence/version probes in the batched command (for example `test -d`, `test -x`, `readlink -f`, `git -C ... describe --tags --always` or the live version file). Cached paths are hints only: if they are outside the approved scope or fail validation, ignore them and ask/fall back rather than expanding access. Only when no valid hint exists should you use the bounded shortlist search below (one batched probe, not repeated scans), and report exact remote paths for user selection when not already specified:

```bash
find "$START_DIR" -maxdepth 4 \( -name createRunDir.sh -o -name geoschem_config.yml -o -name HISTORY.rc -o -name HEMCO_Config.rc \) -print
```

- 确认 Classic 源码根目录与可执行的 `run/GCClassic/createRunDir.sh`（或其符号链接）位置——**本步只记录 `createRunDir.sh` 的位置，绝不运行它**。核对现场源码的实际版本（若找到的是 GEOS-Chem Classic 14.1.1，就明确记录为 14.1.1；若不是，如实报告实际版本）及模板目录。
- 核对已注册的数据根目录：读取现场 GEOS-Chem 数据注册配置（如 `~/.geoschem/config` 或源码/配置中注册的 data root，注意只读、不改动该注册文件）、`GC_DATA_ROOT`，核实报告给用户的注册数据根目录确切路径，以及所需机制/气象/日期/分辨率的数据文件是否存在、可读、空间是否足够。不要只凭目录名推断可用性。
- 只读查找现有的参考 `gcclassic` 编译环境（参考 `CMakeCache.txt`、加载的 module、编译器与 NetCDF/HDF5 实际库前缀），供后续编译参考：

```bash
command -v sbatch sinfo squeue sacct scontrol
sinfo -h -o '%P|%t|%D|%C|%N'
squeue -h -u "$USER" -o '%i|%j|%P|%T|%M|%D|%C|%R'
```

Read partition/user constraints and the reference script. Lack of a scheduler, unclear available memory or missing MPI are questions, not licenses to invent settings. `FreeMem` from a generic `sinfo` summary is not by itself the usable allocation.

**一次 SSH 批量探测：** 把路径存在性、版本、数据根、编译/库和调度器检查合并为一次远程只读脚本（复合命令），使用例如 `printf '@@SOURCE@@\n'` 这样的段标记和每段退出码，便于定位而不重复握手。示例结构（`$SRC`、`$CREATE_RUN`、`$DATA` 由现场已核实值/记忆提示安全引用，不把缓存值当作授权）：

```bash
printf '@@SOURCE@@\n'; test -d "$SRC" && test -x "$CREATE_RUN"; echo "source_check_rc=$?"; readlink -f "$SRC"
printf '@@VERSION@@\n'; (git -C "$SRC" describe --tags --always 2>/dev/null || true)
printf '@@DATA@@\n'; test -d "$DATA" && test -r "$DATA"; echo "data_check_rc=$?"
printf '@@SCHED@@\n'; command -v sbatch sinfo squeue sacct scontrol; sinfo -h -o '%P|%t|%D|%C|%N'
```

这些只是只读查询；若某段失败仍可继续其他互不依赖的只读段，但不得把失败段当成验证通过。把多个命令合并到同一次 `ssh_exec.py` 调用即可；不要为每个 `test`/`grep` 单独连接。如果现场使用不同的 shell、模块初始化或路径引号，按实际等效即可。

**保存已核实的非秘密环境提示：** 完成现场核实、并已建立本次日志后，用 `run_memory.py update-environment` 只写入真实确认过的字段（未核实的选项不要猜填），例如：

```bash
python <skill-dir>/scripts/run_memory.py update-environment \
  --source-root "<source-root>" --source-version "<version>" \
  --data-root "<data-root>" --create-run-dir-script "<createRunDir.sh path>" \
  --reference-run-dir "<verified rundir, if any>" \
  --toolchain "<verified compiler/module description>" \
  --modules "<comma-separated loaded modules>" --partition "<verified partition>"
```

这些只是本地非秘密提示，不能写入口令/私钥或充当服务器上的改动；更新与否都要在日志中简要说明结果。下次第 3 步会先读取它们并用类似上面的批量只读探测重新核实。

| Compiler, NetCDF/HDF5, MPI/OpenMP | Actual reference `CMakeCache.txt`, loaded environment modules, compiler/library discovery and executable linkage; confirm usable paths. |

本步对编译器和库只做**只读发现与路径核实**，不配置、不编译（编译属于第 5 步）。

### 研判启动方案：逐项确定“怎么做、在哪一步、要不要改源码”

**如果用户在技能启动时已经提出想要修改 GEOS-Chem 的方案**（例如改变气象/分辨率/模拟时段、固定某年气象、修改输出诊断、修改排放或某些机制行为等），必须先把方案逐项研判为下面的实施表，而不是把整份方案默认当成要改源代码。**通过现有参数、模板或配置文件开关就能实现的，属于参数配置，不改源代码。** 只读检查现场版本的源码、模板、配置样例/模式、相关读取代码和该版本自有文档，确认功能是否已经受支持；不要凭技能文件名或旧版本记忆臆断键名/选项。

| 用户需求（引用/摘要原文） | 实现方式与具体动作 | 负责步骤 | 是否改源码 | 在该步向用户确认的内容 |
|---|---|---|---|---|
| <需求 1> | e.g. 选择现场已有机制、设定气象/分辨率/层数模板 | 第5步 | 否 | createRunDir 实际选项与构建设置 |
| <需求 2> | e.g. 在 `geoschem_config.yml`/`HEMCO_Config.rc`/`HISTORY.rc` 中设置已有字段；配置 Restart、周期或输出 | 第6步 | 否 | 具体字段、旧值→目标值、输出/约束 |
| <需求 3> | 经查现有配置开关/模板确实无法实现，需要修改 Fortran/KPP/机制方程或代码逻辑；说明所查依据 | 第4步 | 是（待该步确认） | 具体源码文件/函数/修改方案/影响与验证 |

分类原则（必须按现场实际支持能力判断）：

- **第 5 步（模板/构建期选项，不改源码）**：从源码自带机制中选择已有机制（如 Hg 或其他现场模板实际提供的机制）、气象场、网格分辨率、垂直层数、运行模板及 Git 跟踪等 `createRunDir.sh` 已有选项（以及与该选择对应的 `-DMECH` 等编译选择）。这些只是选择现成机制/模板，不等同于修改机制源码。
- **第 6 步（已有参数/配置能力，不改源码）**：模拟起止时间、spin-up/续跑、初始 Restart 与时间校准、所需诊断字段及输出、排放/HEMCO 输入和已有开关、既有的周期 Restart 等，只要当前版本已有相应配置项或受支持的模板/文档机制，就写入对应配置文件（如 `geoschem_config.yml`、`HISTORY.rc`、`HEMCO_Config.rc`）并在第 6 步读回验证。若某项既有参数需要同时影响模板和配置，表中可注明“主步骤+核验步骤”，但**不得因此进入第 4 步改源码**。
- **第 4 步（仅真正需要改源代码）**：只有当用户需求涉及现有配置/模板无法实现的新机制、改变化学反应/物理计算逻辑、修 bug 或改代码行为，且已检查当前源码/配置/文档证明没有现成开关时，才归到第 4 步；注明需要看的具体模块/文件及依据。对暂时不确定能否纯配置实现的项，标注“待核实”，明确还缺什么证据并向用户说明，不擅自假定需要改码，也不把可能不支持的特性直接承诺为纯配置。
- **第 7 步（最后一步：提交并检查任务）**：如果方案包含作业资源/分区/时长偏好或检查监控需求，全部映射到第 7 步，不混入源码修改。进入该步后直接自动单次提交并按 `T0` 做 5 秒/30 秒检查，不再另问是否提交或是否开始检查。若用户未另行指定运行 CPU 核数，映射到第7步的默认运行资源为 **16核（总计，减轻服务器占用）**；用户明确指定其他核数时按用户要求记录。
- **不得用改源码代替参数配置**：凡是已有配置项/模板选项能实现的需求（包括用户在方案里点名“想改某机制”但只是想从现有机制中选择或设置其参数），都必须映射到对应参数或模板步骤，第 4 步跳过。

### 向用户确认本步研判结果与后续步骤

1. 向用户报告源码确切路径与版本、已注册数据根目录路径、数据可读性/空间、工具链与调度器概况；如有多个源码副本，列出编号供用户指明用哪一个（用户只回序号即可）。
2. 展示完整实施表：**每项需求怎么实现、在哪一步做、是否需要改源码、到那一步将向你确认什么**。用户可能在启动消息里已经给出方案；这里要把研判后的落地方式讲清楚，并请用户确认分类（尤其确认哪些属于参数配置、哪些确实要改源码，或纠正遗漏/误解的需求）。**不在第 3 步提前把后续各步的全部具体参数拍板或执行；每个相关步骤开始时再按该步的确认规则向用户确认。**
3. 如果启动时用户没有提供方案：沿用询问 «本次是否需要修改源代码中的机制，或有哪些希望通过参数/配置实现的修改需求？» 如用户回答不需要且没有其他需求，实施表结论为“无需源码改动”；如需要源码改动，记录目标并归入第 4 步待确认。不要替用户臆造需求。
4. **若研判结论为“没有任何需求需要改源代码”**（包括全部可由参数配置/模板实现，或用户明确无需源码修改）：
   - 明确告诉用户：**第 4 步“修改源代码”将跳过，不改任何源码、也不读取第 4 步文件**；日志记录 `Step 4/7 修改源代码 — 跳过（方案无需修改源代码，0 处源码改动）`。跳过不是“完成源码修改”。
   - 因此运行目录方式的确认改在**本步收尾**：向用户问 «本次不改源码，接下来运行目录是用 `createRunDir.sh` 新建，还是直接使用已有 rundir？» 按用户选择解析/确认（与下面无改码分支一致）。确认后才进入第 5 步，不读取 `step-04-edit-source.md`。
5. **若实施表确实有需要改源代码的项**：向用户说明将进入第 4 步，由第 4 步就具体源码文件/函数和修改方案再向你确认；**本步不要询问或确认“使用已有 rundir”**（实际改源码后只能新建，见第 4 步）。

### 无源码修改分支（第 4 步跳过）：本步末确认运行目录方式与路径

仅当上述研判确认 **0 项需要修改源码** 时执行本小节；这些询问/确认在本步完成，实际创建或使用留到第 5 步：

- **用户选择 `createRunDir`（新建）**：让用户给出父目录和运行目录名（接受相对路径、目录名或模糊描述；只给名字时给出拟用的完整路径）。在远程只读解析现有父目录（如子 shell `cd -- '<父目录>' && pwd -P`），展示拟新建的**完整绝对路径**，单独请用户确认允许创建该路径（回“可以/确认/就按这个”即可）。同时说明第 5 步将先确认脚本全部选项再运行 `createRunDir.sh`，并会检查目标路径尚不存在。**本步不运行脚本、不创建任何路径。**
- **用户选择“直接使用已有 rundir”**：让用户说出已有目录（接受相对路径、目录名、`ls` 序号或模糊描述），在服务器上只读解析并展示**完整路径**请用户确认。只读核实目录存在可读、`geoschem_config.yml`/`HISTORY.rc`/`HEMCO_Config.rc` 是否存在、`readlink -f <rundir>/CodeDir` 指向哪个源码目录、是否可写（`test -w`）。**本步不修改任何配置或链接**。若该目录只是只供参考的旧运行，请用户确认它确实可用于本次运行，否则建议改用 `createRunDir` 新建。待第 5 步再核对它与后续步骤计划的一致性。

### 本步边界

本步只读查找、只读研判、询问用户确认实施表/（无改码分支的）运行目录方式与完整路径；**不运行 `createRunDir.sh`、不创建任何服务器或本地业务目录/文件、不修改任何源码或配置、不编译**。第 2 步用户顺带提到的子目录只作参考，不自动决定。本步产生的路径解析/候选命令都是只读。

## 完成判定与交接（必须满足后才进入下一步）

- 已向用户报告核实后的确切远程路径：源码位置与版本（如 GEOS-Chem Classic 14.1.1）、`createRunDir.sh` 位置（仅记录未执行）、已注册数据根目录及所需数据可读性/空间、工具链/编译库与调度器只读概况。
- 已把用户启动时给出的方案（如有）研判成逐项实施表并在汇报中展示：每项需求→实现方式/动作→负责步骤→是否需要改源码→在该步确认的内容；已获用户对分类的明确确认（或已明确回答是否修改源码及其他需求）。没有把可参数化需求误归源码修改；充分查找了现场既有选项/文档后才判定需要改源码的项，不确定项已如实标出并询问。
- **若结论为无需改源码**：已明确告知用户并记录“第 4 步跳过（0 处源码改动）”；已按无源码修改分支向用户确认运行目录方式（`createRunDir` 或已有 rundir）及完整路径（新建有创建许可，已有完成只读核查）；下一步直接是第 5 步，**不读取第 4 步文件**。
- **若结论为需要改源码**：已说明下一步进入第 4 步确认具体源码文件与修改方案；本步未先行确认已有 rundir。
- 已将本步用简洁摘要追加到本次对话本地文件夹中的单一运行日志（非服务器）：概括源码版本/路径、数据根目录、工具链概况和只读核查结果；把**方案实施选择**（需求→实现方式→负责步骤→是否改源码、是否跳过第 4 步、无改码分支运行目录方式/路径等）以结构化“决策结果”表记录，并写明用户确认/纠正或默认依据；若跳过第 4 步明确记 0 处源码改动。明确写出本步只读、未运行 `createRunDir.sh`、未修改任何服务器或本地业务文件（0 个文件改动；日志自身追加除外）；日志已读回确认。
- 若用户未要求本次不保存记忆，已将本步现场核实、非秘密且与当前服务器匹配的环境提示（至少源码路径/版本、数据根、可用的 `createRunDir.sh` 路径；工具链/模块/分区等仅在已核实时）通过 `run_memory.py update-environment ...` 写入本地环境记忆，并在日志“其他改动”中简洁记录成功/失败；若用户要求不保存，日志记“未写记忆”；若更新失败，如实说明下次不能利用这些提示，不影响当前已完成的只读核实。
- 未读取后续步骤文件（未获确认前）。获用户确认后：若需要改源码，先 `read` `references/step-04-edit-source.md`；若跳过第 4 步，**不要读第 4 步文件**，直接 `read` `references/step-05-compile.md` 进入第 5 步。

交接汇报格式（使用用户当前语言）：在回复末尾固定给出两部分——① `当前步骤：3/7 寻找 GEOS-Chem` 及已核实路径/版本证据、完成状态、**方案实施表概要**和日志已追加；② `下一步将要做什么`：按研判分支写清——若需要改源码，下一步是 **4 修改源代码**：将就实施表中归第 4 步的每项需求说明所查代码、拟改文件/函数/具体方案和影响，等你明确确认后才在授权隔离副本最小修改，并用结构化记录写明改动文件、总行数、改动行数/行号、具体代码内容和简短目的；实际改码后不能用已有 rundir，只能新建 `createRunDir`。若无需改源码，明确写 **第 4 步已跳过（0 处源码改动）**，下一步是 **5 编译**：将先在本步已选定/确认的目录上执行——`createRunDir` 分支先逐项向你确认脚本菜单选项（机制、气象场常用建议默认 MERRA-2、分辨率 2°×2.5°、层数 47 等，实际默认需你确认）再建目录；已有 rundir 分支只读核对 `CodeDir` 等；同时落实实施表中归第 5 步的模板/构建选择并执行编译。 需要你确认或提供：确认实施分类/是否跳过第 4 步；无改码分支确认运行目录方式与完整路径；若改码，到第 4 步再确认具体修改方案。 在你确认或明确回复“继续/下一步”之前，我不会读取下一步文件，也不会执行上述动作。若还缺方案信息，写清待澄清项并停在本步。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
