# Step 3/8 — 寻找 GEOS-Chem (Find GEOS-Chem)

> 文件定位：本文件只服务第 3 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 2 步已确认工作区边界（GEOS-Chem 模型位置）并获用户确认完成。

## 本步细则

在本步把 `$START_DIR` 设为用户在第 2 步确认的远程工作区边界（或该边界内用户指定的参考根目录）。所有搜索和读取只在这个远程范围内进行，不越界到未批准的父目录/兄弟目录，更不回到本机搜索。

After the user confirms the resolved remote workspace path (from step 2), read-only inspection may search only that user-confirmed root/reference and its subdirectories (not a parent or sibling that was not approved, and never a local workspace or unrestricted `/`). Report a shortlist with exact remote paths and ask the user to select a candidate when the target is not already specified:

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

| Compiler, NetCDF/HDF5, MPI/OpenMP | Actual reference `CMakeCache.txt`, loaded environment modules, compiler/library discovery and executable linkage; confirm usable paths. |

本步对编译器和库只做**只读发现与路径核实**，不配置、不编译（编译属于第 5 步）。

### 找到源码和数据根目录后：本步只问“是否需要修改源代码中的机制”

当在工作区内找到了 GEOS-Chem Classic 14.1.1 源码（或现场实际版本）和已注册的数据根目录后：

1. 向用户报告源码确切路径与版本、已注册数据根目录路径、数据可读性/空间、工具链与调度器概况；如有多个源码副本，列出编号供用户指明用哪一个（用户只回序号即可）。
2. **只向用户确认一个问题**：«工作区内已找到 GEOS-Chem Classic <版本，如 14.1.1> 源码和已注册的数据根目录。请问是否需要修改源代码中的机制？» 给出两个简明选项供用户直接选：
   - **不需要**：沿用现有源码机制（第 4 步将记录 0 处源码改动）；
   - **需要**：请用户顺带说明要改哪个机制、模块或计算过程（例如 KPP 机制、干沉降或自定义 Hg 模块等，以用户回答为准，不替用户发明改动）。
3. **本步禁止事项**：不询问或执行 `createRunDir`、不创建任何运行目录或新文件夹（运行目录方式放在第 4 步末按“是否实际改了机制”处理：0 改动才可选已有 rundir，改了机制只能用 `createRunDir` 新建）；不修改任何源代码；不编译。如果第 2 步里用户曾顺带提过某个已有目录，只作为参考信息记下，不在本步替用户决定用它还是新建。

## 完成判定与交接（必须满足后才进入下一步）

- 已向用户报告核实后的确切远程路径：源码位置与版本（如 GEOS-Chem Classic 14.1.1）、`createRunDir.sh` 位置（仅记录未执行）、已注册数据根目录及所需数据可读性/空间、工具链/编译库与调度器只读概况。
- 已向用户明确提问“是否需要修改源代码中的机制”并**收到了用户的明确回答**（不需要，或需要及大致目标）；未改动源码、未创建任何运行目录。
- 若用户回答机制问题的同时也说了“继续/进入下一步/直接改吧”等推进意思，视为同时确认第 3 步完成，可直接进入下一步读取；否则简要复述记录的选择并请用户确认进入第 4 步（用户回“继续”即可）。
- 未读取 `step-04-edit-source.md`（未获确认前）。确认后先用 `read` 读 `references/step-04-edit-source.md`。

交接汇报格式（使用用户当前语言）：在回复末尾固定给出两部分——① `当前步骤：3/8 寻找 GEOS-Chem` 及本步已核实的证据（源码版本/路径、数据根目录）、完成状态和用户对“是否修改源代码机制”的回答；② `下一步将要做什么`：下一步是 **4 修改源代码**。它将会做：按你刚才的回答处理源码机制——若不需要修改则记录 0 处源码改动与基线哈希；若需要修改则先列出具体文件、改动范围与方案给你确认，只在授权的新源码副本做最小修改并保留修改前后证据；源码处理完后按是否实际改了机制分流：0 改动时才问你是否选 `createRunDir` 或已有 rundir；若实际改了源码机制则不能用已有 rundir，会直接说明并要求用 `createRunDir` 新建、与你确认新建完整路径（询问/确认在第 4 步末，实际建目录在第 5 步编译前）。 需要你确认或提供：若要改机制，说明具体改动内容并确认拟改文件与范围；随后按上述分流确认运行目录方式与完整路径。 在你确认或明确回复“继续/下一步”之前，我不会读取下一步文件，也不会执行上述动作。 若本步尚未完成（例如还在等你回答是否需要修改机制），则写清还在等你回答这个问题，并预告收到回答后的上述下一步动作。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
