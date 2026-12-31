# Step 6/7 — 配置参数 (Configure parameters)

> 文件定位：本文件只服务第 6 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 5 步编译与安装已验证成功并获用户确认。

## 本步细则

Only configure at its ordered step from user decisions and verified template/data. Read relevant blocks completely, make minimal precise edits with readback (prefer a temporary file and atomic rename); re-read before changing again. Do not alter a reference/global toolkit to make the new run work. If an authorized change alters later behavior, record the new event rather than erasing previous values.

### 快速路径（先按此执行）

1. 将启动方案中归第 6 步的需求映射到当前版本的精确字段/目标值，向用户展示并经本步确认；周期 Restart 间隔单独询问并等待选择。
2. 只编辑需要修改的 `geoschem_config.yml`、`HEMCO_Config.rc`、`HISTORY.rc` 等文件；用已核实的模板/参考和已确认参数作为候选值，不做无关全树搜索。
3. 配置完成后，把多个独立读回检查（YAML/rc 字段、HISTORY 集合、Restart 时间属性/数组校验）合并为一次 SSH 只读调用，带分段标记/退出码。出错就读回问题字段，不覆盖已确认值。
4. 日志只写简短摘要、结构化决策表和关键改动，不强制逐文件全文/哈希。

### 在本步向用户确认方案中归第6步的参数配置项

如果用户启动时已有方案，第3步实施表已逐项研判并列出归第6步的需求（如日期/气象/固定年份气象机制/输出诊断/HEMCO开关/Restart/周期Restart等）。本步开始配置前，把这些需求逐项映射为本版本当前模板/配置模式中**确实存在的字段和拟改值**（写明文件、字段、当前值/继承值、目标值、预期结果、依赖/限制），向用户展示并取得本步的明确确认后再写入。即使具体数值在启动方案中已经给出，也要在本步按已验证的现场字段落地并确认执行清单后再修改；已明确的值不必重新讨论，但不可未经本步确认直接写。

**参数可实现的绝不改源码**：若某项可通过本步已有参数/配置实现，就在本步配置，不改源代码。若核对时发现某需求在第3步被误判为纯配置、实际必须改源代码，立即暂停：不编辑源代码、不擅自扩大本步改动，把证据与原因告知用户并返回第3步更新实施表；若需要改码，须按第4步再次向用户确认具体方案。对第3步未覆盖的新增需求同样先判明归属再行动。

先核对本步需要的用户输入来源（只列当前步骤仍缺的项目，不一次抛长问卷；周期 Restart 间隔必须单独问并等待回答）：

| Item | Where it comes from |
|---|---|
| Mechanism, meteorology, resolution, vertical levels | User; for “same settings”, read current reference `geoschem_config.yml`. |
| Start/end date, spin-up/analysis periods | User or explicit inheritance from reference. Verify date format and whether end is exclusive. |
| Initial conditions/restart | Named input, or the reference run's initial Restart. Check filename, internal time and required variables. |
| Diagnostic collections | User or reference `HISTORY.rc`. Inspect custom code for required diagnostic fields. |
| Periodic Restart output | **Ask and wait for a choice.** Recommend **every year** as default; offer a custom interval. Ignore old `End` as an answer only when the user explicitly selected it for this run. |

### 主设置与排放

Check `geoschem_config.yml` mechanism, dates, met, resolution, levels and data root. Typical key shape, **exact format depends on live schema/version**:

```yaml
simulation:
  name: <MECHANISM>
  start_date: [YYYYMMDD, 000000]
  end_date: [YYYYMMDD, 000000]
  met_field: <MET_FIELD>
  resolution: <RESOLUTION>
  num_levels: <LEVELS>
```

- For “through the end of year Y”, use the exclusive boundary `(Y+1)-01-01 00:00:00` and state it. Use structured YAML or strict anchored edits and verify these values are not accidentally changed in another section.
- When reproducing, compare the new values with the live reference; only desired differences should occur. Keep new absolute locations specific to this task, not hidden old identities in a generic template.
- Inspect HEMCO restart input flags/filename patterns/data root and check whether unchanged defaults fit the scientific request. Do not silently change mechanism/emissions to suppress an error.

- “到某年末结束”（through the end of year Y）必须按排他边界写为 `(Y+1)-01-01 00:00:00` 并向用户说明；若用户要求“2015 年后气象场保持恒定”等固定气象方案，按当前版本源码/文档支持的固定气象年或重复驱动机制设置，核对实际气象文件年份覆盖范围并在汇报中写明具体机制与所用气象年份，不要臆造键名或偷改模拟时间范围。

### 诊断与周期 Restart（`HISTORY.rc`）

Check the appropriate active collections, e.g. Restart, SpeciesConc, MercuryEmis/DryDep/WetLossConv/WetLossLS as relevant. Validate `EXPID`, files/directories, sampling frequency, duration, mode and active collection flags. Include fields in the correct collection list, not other collections or comments. Preserve other diagnostics when changing Restart scheduling.

**Periodic Restart output (mandatory checkpoint).** Read the active collection named `Restart` and `.frequency`, `.duration`, `.mode`, `.fields`, `.filename`. The common template `'End'` for frequency and duration writes only at the simulation end: it does **not** mean yearly. Initial input reading happens in HEMCO and is separate from this output schedule. User's approved interval applies to both `.frequency` and `.duration` with the supported pairing; do not disable high-frequency Restart, change `instantaneous`, drop fields, or repurpose another diagnostic collection.

- For the **default yearly** option (if supported and the duration is sufficient), GEOS-Chem Classic commonly uses `00000100 000000` for each of `Restart.frequency` and `Restart.duration`; it is a **`YYYYMMDD hhmmss` style operator, not a literal date**. Monthly and daily operators differ (`00000100 000000` for month and `00000001 000000` for day in the documented convention). Verify from installed source before applying a nonstandard interval.
- **Custom** examples, only when supported/confirmed: every 6 hours `00000000 060000`, 7 days `00000007 000000`, 30 days `00000030 000000`, 2 years `00000200 000000`; do not guess natural-month/year operators (`00000600 000000` etc.) from the format alone. Inspect installed History utilities for time-string conversion, `DeltaYMD/DeltaHMS`, `FileWriteYmd/Hms`, `FileCloseYmd/Hms`, allowed equal/paired values, and whether an operator means months or years. Translate the user's chosen interval with that evidence; retain original values for audit. If the required period is ambiguous or unsupported, tell the user and ask for a feasible precise interval.
- Keep required punctuation/quotes consistent with the file, and don't edit only one of a paired frequency/duration. Check parsing log for the actual Frequency/Duration and `No diagnostic output will be created for collection: "Restart"`. An interval longer than the run cannot be advertised as producing a recurring checkpoint. For example, a 6-month run does not meet a “every 6 months” requirement (it needs at least that span to reach the first write); ask about accepting such an interval with a later first write or end-only output. Never choose for the user. Don't assume version 14.1.1 behavior is shared by every future release.
- Verify count/scheduling after crossing the first interval. The initial restart file already in the input directory is not a produced checkpoint; annual output is not monthly by default. Report the selected/effective period and actual observed files without mislabeling `'End'` as a bug when the user authorized it.

**Custom Hg diagnostics check.** Some custom `drydep_mod.F90` implementations unconditionally assign `State_Diag%DryDepVellu1`…`DryDepVellu20`. Their diagnostic buffers are allocated only when the HISTORY entries enable those diagnostics; missing entries can cause a `DEPVEL` SIGSEGV on null writes. For such code ensure the correct `DryDep.fields` contains all referenced cases. The previously encountered custom Hg suffix set is `DryDepVellu1_Hg0`…`DryDepVellu20_Hg0` (20 entries); confirm actual names/cases/allocation logic from the live source rather than extrapolating to another model. Keep missing custom diagnostics fix confined to the new run and record changes; don't suppress source writes or old run entries. After failure, report evidence and obtain authorization for edits/resubmission.

### 初始 Restart 输入与时间校准

**推荐修改参考：技能附带的 Hg Restart 样例（只读参考，不是通用初始场）**

- 读取 [Hg Restart 参考说明](../templates/hg-restart/README.md)：随技能保存的参考文件为 `templates/hg-restart/GEOSChem.Restart.20130101_0000z.nc4`（**68,375,971 字节**，SHA-256 `0faf35bdc6027ac40781c68658b89674bab0eb489916e9ec092dda97598e36c5`）。当用户方案涉及准备、修改或校准 Hg Restart 时，本步先读该说明与目标运行的 HEMCO/HISTORY/机制源码要求，再向用户提出有依据的推荐修改方案；**只有在本步向用户确认具体目标文件、修改内容与时间值后才可执行**。
- 已核实的样例结构：`time=1`、`lev=47`、`ilev=48`、`lat=91`、`lon=144`，约 2°×2.5°、47 层；68 个变量含 33 个 Hg `SpeciesRst_*`（如 `SpeciesRst_Hg0`、`SpeciesRst_HgCl`、`SpeciesRst_HgBr`、`SpeciesRst_PHg0` 等，`float32(time,lev,lat,lon)`，`units="mol mol-1 dry"`）和 7 个雪/海洋 Hg `Chem_*` 状态变量（`float32(time,lat,lon)`，`units="kg"`），另有非 Hg `SpeciesRst_*`、坐标/气象/辅助变量。目标机制或网格不同时字段可能不同，**不得仅凭样例增删变量或照搬 shape**。
- 样例时间差异必须核实：文件名 `20130101_0000z`，`time:units="minutes since 2013-01-01 00:00:00"`、`time:calendar="gregorian"`、原始 `time[0]=0.0`，但全局属性 `simulation_start_date_and_time="2007-01-01 00:00:00z"`、`simulation_end_date_and_time="2020-01-01 00:00:00z"`；不得只看文件名或全局起止属性断定状态有效时间。若用户要求以该参考为底稿得到目标初始时刻的 Restart，先在获批的新工作副本上复制原文件并核对复制完整性，再按用户确认的方案仅校准时间元数据（如 `ncatted` 设置 `time:units`，示例见下），读回时间属性、坐标和时间值，验证变量数据数组除有意元数据外不变。日志简明记录关键属性旧值→新值、数组校验结果与用户授权，无需逐文件哈希或完整修改过程。若需更改变量集合、插值、重算物理状态或补全数据，先向用户说明这不是单纯时间校准，取得明确确认后再做。
- **只读样例保护**：不得原地编辑随技能的参考 `.nc4`，不把技能目录当运行目录；不得把样例自动上传或直接覆盖目标/参考运行的 Restart。现有/原始 Restart 始终保留，只在授权的新副本上修改。

Read HEMCO restart filename/extension/flag, check matching files and source/experiment identity. Cold starts must have appropriate initial conditions; continuation/hot starts need the valid prior state. **Changing a filename does not change NetCDF time metadata.**

- Inspect `time:units`, calendar, values, dimensions and required variables. Typical time units are `minutes since <reference date> UTC`; `time` is absolute relative to that origin. Confirm the model's first simulated date/time matches the intended state.
- If the user supplied a restart for a different reference date, preserve original bytes; copy only into the new run before changing that authorized copy's time origin with `ncatted` or structured NetCDF writer. Example only after inspecting attributes:

```bash
ncatted -a units,time,m,c,"minutes since YYYY-MM-DD HH:MM:SS UTC" "$NEW_RESTART_COPY"
ncdump -h "$NEW_RESTART_COPY" | sed -n '/time:units/p'
```

- Verify copy integrity (size/hash may be checked but need not be logged), compare variable arrays to the source to confirm data unchanged except the intended time metadata, and check permissions. In the concise log record the key metadata old→new values, array-validation result and reason. Do not alter the original reference Restart or reuse calibrated BASE as a new calibration.
- A missing/dropped restart, mismatched time or wrong starting date calls for inspection of HEMCO path, HISTORY Restart filename template, start date and units, not blind resubmission.

### 周期 Restart 间隔必须询问并等待用户选择

For “same as before”, verify from the live reference and record only differences requested now. This scientific-settings shortcut never authorizes automatic SSH reuse, a remote working root, a new folder or a new local evidence destination; the existing ongoing log is stored locally in the current conversation folder, not on the server. Confirm scientific choices you cannot infer. **Regardless of prior settings, ask the user which periodic Restart interval to use for this new simulation**; do not infer it from a default `End`, a general diagnostic frequency or another experiment.

Before finalizing step 6 settings, ask a numbered question in the **user's language**. For English, e.g.:

```text
How often should this simulation write Restart files? These are checkpoints for
future continuation, not the initial Restart input interval.
1. Once per year (recommended default)
2. Custom interval — give the number and unit (hours, days, months or years),
   and say whether it should be at 00:00 UTC.

You can reply directly, e.g. “yearly” or “every 6 hours”.
```

Use the same options in Chinese for Chinese users. Absence of an answer is not permission to select the default. If using an explicit value only for a separate, reversible preparation and deferring the final setting, keep it pending rather than claiming it was chosen. If the user explicitly chooses **no periodic Restart; write only at the end**, record that specific override and do not call it the yearly default.

本步只配置和读回校验运行参数文件，不生成提交动作，不运行 `sbatch`；Slurm 脚本准备与提交属于第 7 步。

### 运行日志：简单摘要与结构化选择

在本步执行过程中和完成前，按主管规则向**本次对话本地文件夹**中的单一 `modification-log-<run-id>.md` 追加（非服务器），只记摘要、选择结果和必要代码改动，不写全文快照或逐文件哈希：
- **结构化决策结果**：把机制、气象/固定气象年机制、网格/分辨率/层数、模拟起止时间、HEMCO/排放开关、初始 Restart 来源与校准、诊断输出、周期 Restart 间隔等最终采用的字段/值及依据，写入 `事项 | 可选结果 | 最终选择/结果 | 依据` 表。用户明确选择的周期 Restart 间隔必须单独写清结果（含“只写末尾”或“每年”等）；默认/推断值注明来源，不冒充用户选择。
- **其他改动摘要**：对实际修改的 `geoschem_config.yml`、`HISTORY.rc`、`HEMCO_Config.rc`、自定义配置、初始 Restart 副本或 NetCDF 属性等，每个文件用一行记录路径、主要字段旧值→新值和读回结果即可；无需完整旧/新文件内容、文件大小或 SHA-256。Restart 时间元数据改动写清关键属性旧值→新值，并记“数值数组未变校验通过/失败”。
- **代码改动**：若手工编辑了文件内的脚本/模板代码，按“源码/代码修改”结构记录文件、总行数、改动行数/行号、具体内容、简短目的；仅在 YAML/rc 中配置值不属于代码改动。
- 若命令/校验失败，记关键错误和实际状态；若最终没有文件改动，明确写“0 个文件改动”及只读核对结果。日志读回成功是本步完成条件之一。

日志写入并读回成功是本步完成的一部分。

**批量读回（减少 SSH 往返）：** 在变更完成后，把互不依赖的参数读回检查集中到一次 SSH 只读调用（如多个 `grep`/`ncdump -h`/Python NetCDF 属性与数组校验），用清晰段标记和每段退出码定位；若某段失败，只重试该只读检查，不重复写入、不把失败项记成通过。不要在修改前/后各自反复全文件扫描。

## 完成判定与交接（必须满足后才进入下一步）

- 机制、气象、网格、分辨率、层数、起止时间（含排他结束边界）、数据根目录、HEMCO 输入/排放开关均已读回核对，符合用户目标。
- 初始 Restart 文件与内部 `time:units` 时间原点匹配；若改了新副本时间元数据，已读回属性/时间轴并确认数值数组未变（日志记关键属性旧值→新值及校验结果）。
- 周期 Restart 间隔已由用户明确选择（或用户明确选择只写末尾），`.frequency`/`.duration` 成对一致且语法经当前版本核实；自定义 Hg 干沉降诊断字段（如适用）已对照源码核实。
- 第3步实施表中分配给第6步的每项需求已映射为具体配置字段/拟改值，并在本步修改前向用户展示确认后执行；凡参数/配置可实现的均未改动源代码；如发现需源码改动已暂停并回第3步重新研判确认。
- 已把本步摘要、结构化参数/周期 Restart 选择、各文件关键改动和结果写入单一日志并读回确认；无改动则已明确记 0 改动，手工改过代码时已结构化记录文件、总行数、改动行数/行号、具体内容和目的。
- 向用户汇总第 6 步最终参数，等用户明确确认后再用 `read` 读 `references/step-07-submit.md`。

交接汇报格式（使用用户当前语言）：在回复末尾固定给出两部分——① `当前步骤：6/7 配置参数` 及本步已核实的证据、完成状态和仍待解决的事项；② `下一步将要做什么`：下一步是 **7 提交并检查任务**（最后一步，原第8步检查已并入）。它将会做：直接核对或准备 Slurm 脚本，按用户已指定的作业名/分区/资源或现场核实值核对（未指定核数用默认16核），只执行一次 `sbatch --parsable` 并同时记录 UTC 时间锚点 `T0`，随后自动完成 5 秒早期错误检查、无确认错误时做 30 秒运行检查与实测 ETA；不再询问“是否提交”或“是否开始检查”。 需要你确认或提供：确认第 6 步参数/证据完成并明确进入第 7 步；若第 6 步仍有缺失的科学参数或周期 Restart 间隔，先补齐这些参数。进入第 7 步后提交与初始检查自动执行，不需要再次确认。 在你确认本步完成或明确回复“继续/下一步”之前，我不会读取第 7 步文件，也不会执行上述自动提交与检查动作。 若本步尚未完成，则写清本步还差什么，并说明完成本步后将进入的下一步动作（仍须先完成本步并获你确认）。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
