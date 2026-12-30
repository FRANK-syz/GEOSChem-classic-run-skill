# Step 3/8 — 寻找 GEOS-Chem (Find GEOS-Chem)

> 文件定位：本文件只服务第 3 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 2 步工作区边界、目标目录及（如为新目录）创建权限均已获用户明确确认。

## 本步细则

在本步把 `$START_DIR` 设为用户在第 2 步确认的远程工作区边界（或该边界内用户指定的参考根目录）。所有搜索和读取只在这个远程范围内进行，不越界到未批准的父目录/兄弟目录，更不回到本机搜索。

After the user confirms the resolved remote workspace path (from step 2), read-only inspection may search only that user-confirmed root/reference and its subdirectories (not a parent or sibling that was not approved, and never a local workspace or unrestricted `/`). Report a shortlist with exact remote paths and ask the user to select a candidate when the target is not already specified:

```bash
find "$START_DIR" -maxdepth 4 \( -name createRunDir.sh -o -name geoschem_config.yml -o -name HISTORY.rc -o -name HEMCO_Config.rc \) -print
```

- Confirm Classic sources and the executable `run/GCClassic/createRunDir.sh` (or its symlink); check version and template generation.
- Read site GEOS-Chem data registration (e.g. `.geoschem/config` if present), `GC_DATA_ROOT` and whether files needed by mechanism/met/date/resolution are present, readable and have space. Do not infer availability from directory names alone.
- Find an existing successful `gcclassic` build, its `CMakeCache.txt`, toolchain loads and actual NetCDF/HDF5 library prefixes.

```bash
command -v sbatch sinfo squeue sacct scontrol
sinfo -h -o '%P|%t|%D|%C|%N'
squeue -h -u "$USER" -o '%i|%j|%P|%T|%M|%D|%C|%R'
```

Read partition/user constraints and the reference script. Lack of a scheduler, unclear available memory or missing MPI are questions, not licenses to invent settings. `FreeMem` from a generic `sinfo` summary is not by itself the usable allocation.

| Compiler, NetCDF/HDF5, MPI/OpenMP | Actual reference `CMakeCache.txt`, loaded environment modules, compiler/library discovery and executable linkage; confirm usable paths. |

本步对编译器和库只做**只读发现与路径核实**，不配置、不编译（编译属于第 5 步）。

### 仅在需要且已获目录创建授权时准备运行目录

Before creating a directory, explicitly re-check that this fresh activation's user reply authorizes creation of this **exact proposed server-side absolute target**, not merely that they supplied the name or agreed to a parent. If it was not explicitly authorized, show the full path and ask; wait for confirmation. Do not substitute `$HOME`, a profile's directory, a previous chat location or a suggested path. Once confirmed, check the remote target does not exist. Only create that target remotely. If a proposed intermediate path, reference, build or generated output folder was not authorized for this activation, ask for that exact path before creation. A user who directs use only of existing folders means no new folders even if this workflow normally creates a run; pause with the missing location and ask.

When the user has reached the authorized directory setup, in the confirmed remote source directory run `createRunDir.sh` interactively, reading each displayed prompt. **Do not blindly replay menu numbers**: map the actual label to the mechanism, or record the user's confirmed template/source choices for the parameter step. The CLI's prompts for choosing the mechanism, grid, parent path or directory name are decisions; they don't grant permission to run later source edits or compilation. If this interactive step makes a new folder, only run it after the user's explicit creation permission for that exact path, and only for the already authorized setup. A PTY may be required; stop at unexpected prompts or nonzero status, do not recreate an existing directory. Confirm template validity, the input/output and `build`/`CodeDir` links, shared-source risks, and before-values before edits. Keep factual creation/template checks distinct from later requested scientific parameter customizations.

若第 2 步用户指定使用**已有**运行目录，则只读核对它与新实验目标兼容，不运行 `createRunDir.sh` 重建、不删除或覆盖。若 `createRunDir.sh` 会连带创建第 2 步未明确授权的额外目录，先停下向用户说明并请求这些具体路径的授权。

## 完成判定与交接（必须满足后才进入下一步）

- 已向用户报告确切远程路径：Classic 源码/`createRunDir.sh`、输入数据根目录及所需数据可读性、参考运行（如有）、编译器/NetCDF/HDF5 库路径与调度器状态。
- 目标运行目录已确定：要么是用户确认使用的已有目录（已核实），要么是经明确授权并已验证创建的新独立运行目录；未改动参考运行或共享源码。
- 未做源码修改（第 4 步）、未编译（第 5 步）。汇报后等用户确认进入第 4 步，再用 `read` 读 `references/step-04-edit-source.md`。

交接汇报格式（使用用户当前语言）：在回复末尾固定给出两部分——① `当前步骤：3/8 寻找 GEOS-Chem` 及本步已核实的证据、完成状态和仍待解决的事项；② `下一步将要做什么`：下一步是 **4 修改源代码**。它将会做：核对目标源码副本（含 `CodeDir` 链接指向与是否共享），与你确认是否需要改源码；如需改动，列出具体文件、范围和理由，只在授权的新隔离副本做最小修改并保留前后证据（无需改动则记录 0 处修改）。 需要你确认或提供：说明要修复或定制的目标，确认拟改文件清单与范围，或确认“无需修改源码”。 在你确认或明确回复“继续/下一步”之前，我不会读取下一步文件，也不会执行上述动作。 若本步尚未完成，则写清本步还差什么，并说明完成本步后将进入的下一步动作（仍须先完成本步并获你确认）。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
