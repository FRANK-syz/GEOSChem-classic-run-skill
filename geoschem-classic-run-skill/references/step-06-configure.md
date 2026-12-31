# Step 6/8 — 配置参数 (Configure parameters)

> 文件定位：本文件只服务第 6 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 5 步编译与安装已验证成功并获用户确认。

## 本步细则

Only configure at its ordered step from user decisions and verified template/data. Read relevant blocks completely, make minimal precise edits with readback (prefer a temporary file and atomic rename); re-read before changing again. Do not alter a reference/global toolkit to make the new run work. If an authorized change alters later behavior, record the new event rather than erasing previous values.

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

Read HEMCO restart filename/extension/flag, check matching files and source/experiment identity. Cold starts must have appropriate initial conditions; continuation/hot starts need the valid prior state. **Changing a filename does not change NetCDF time metadata.**

- Inspect `time:units`, calendar, values, dimensions and required variables. Typical time units are `minutes since <reference date> UTC`; `time` is absolute relative to that origin. Confirm the model's first simulated date/time matches the intended state.
- If the user supplied a restart for a different reference date, preserve original bytes; copy only into the new run before changing that authorized copy's time origin with `ncatted` or structured NetCDF writer. Example only after inspecting attributes:

```bash
ncatted -a units,time,m,c,"minutes since YYYY-MM-DD HH:MM:SS UTC" "$NEW_RESTART_COPY"
ncdump -h "$NEW_RESTART_COPY" | sed -n '/time:units/p'
```

- Record original/source hash and calibrated hash; compare variable arrays to the source to verify data unchanged except the intended time metadata, check size/permissions. Log before/after values and reason. Do not alter the original reference Restart or reuse calibrated BASE as a new calibration.
- A missing/dropped restart, mismatched time or wrong starting date calls for inspection of HEMCO path, HISTORY Restart filename template, start date and units, not blind resubmission.

### 周期 Restart 间隔必须询问并等待用户选择

For “same as before”, verify from the live reference and record only differences requested now. This scientific-settings shortcut never authorizes automatic SSH reuse, a remote working root, a new folder or a new local log/evidence destination. Confirm scientific choices you cannot infer. **Regardless of prior settings, ask the user which periodic Restart interval to use for this new simulation**; do not infer it from a default `End`, a general diagnostic frequency or another experiment.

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

### 持续日志：记录每个参数文件的修改过程

对你在本步实际写入、编辑、临时替换或复制修改的**每个文件**（如 `geoschem_config.yml`、`HISTORY.rc`、`HEMCO_Config.rc`、自定义参数文件、初始 Restart 副本、`ncatted` 修改的 NetCDF 时间属性等），立即按事件追加到用户批准的持续日志：
- 文件路径（remote scope）、操作类型与命令/工具、修改原因、用户授权/选择依据；
- 修改前状态：`-`/不存在、SHA-256、完整旧内容或对应旧字段值；对 Restart NetCDF 记修改前属性/元数据；
- 修改过程：临时文件→改后读回→原子替换/原地 `ncatted` 等每一中间步骤及每次中间编辑事件（多次修改逐次追加，不覆盖旧记录）；
- 修改后状态：新值/完整新内容、大小、SHA-256、重新读取验证；若校验失败或命令失败如实记录错误、实际状态及恢复/暂停情况；
- 记录用户对周期 Restart 间隔的明确选择及每项科学参数的实际取值/来源。若本步最终未修改任何文件，也明确追加“0 个文件改动”及只读核对结果，不得省略不写。

日志写入并读回成功是本步完成的一部分。

## 完成判定与交接（必须满足后才进入下一步）

- 机制、气象、网格、分辨率、层数、起止时间（含排他结束边界）、数据根目录、HEMCO 输入/排放开关均已读回核对，符合用户目标。
- 初始 Restart 文件与内部 `time:units` 时间原点匹配；若改了新副本时间元数据，已验证数组值不变并有哈希/属性证据。
- 周期 Restart 间隔已由用户明确选择（或用户明确选择只写末尾），`.frequency`/`.duration` 成对一致且语法经当前版本核实；自定义 Hg 干沉降诊断字段（如适用）已对照源码核实。
- 第3步实施表中分配给第6步的每项需求已映射为具体配置字段/拟改值，并在本步修改前向用户展示确认后执行；凡参数/配置可实现的均未改动源代码；如发现需源码改动已暂停并回第3步重新研判确认。
- 已将本步每个文件的修改前/过程/修改后、哈希、参数与用户决定追加到持续日志并读回确认（无改动则已明确记 0 改动）。
- 向用户汇总第 6 步最终参数，等用户明确确认后再用 `read` 读 `references/step-07-submit.md`。

交接汇报格式（使用用户当前语言）：在回复末尾固定给出两部分——① `当前步骤：6/8 配置参数` 及本步已核实的证据、完成状态和仍待解决的事项；② `下一步将要做什么`：下一步是 **7 提交作业**。它将会做：在运行目录核对或准备 Slurm 脚本并核对作业名、分区、节点/核数/内存/时长等资源；请求你对这份脚本和资源的明确提交许可，获准后只执行一次 `sbatch --parsable` 并同时记录 UTC 时间锚点 `T0`。 需要你确认或提供：审阅脚本与资源，明确给出提交许可（本步不会未经你许可就提交）。 在你确认或明确回复“继续/下一步”之前，我不会读取下一步文件，也不会执行上述动作。 若本步尚未完成，则写清本步还差什么，并说明完成本步后将进入的下一步动作（仍须先完成本步并获你确认）。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
