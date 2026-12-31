# Hg Restart 参考样例（推荐修改参考）

## 随技能保存的文件

- 参考文件：`templates/hg-restart/GEOSChem.Restart.20130101_0000z.nc4`（原样保留的用户参考文件，只读参考用途）
- 文件大小：**68,375,971 字节**
- SHA-256：`0faf35bdc6027ac40781c68658b89674bab0eb489916e9ec092dda97598e36c5`
- 用途：作为 **GEOS-Chem Classic Hg 模拟的 Restart 修改/核对参考样例**。保留原样以便对照变量集合、维度、数据类型、属性和时间坐标写法。

> **重要限制：这是参考样例，不是所有 Hg 模拟的通用强制模板，也未经本技能验证可直接用于任意目标运行。** 目标机制、版本、分辨率、垂直层、时间与所需 Restart 字段可能不同；必须以目标运行现场源码、HEMCO/HISTORY 配置和用户确认的方案为准。不要直接把本参考文件当成已确认的初始场或覆盖真实运行文件。

## 已核实的 NetCDF 结构（经 `ncdump -h` 与只读读取确认）

- 格式/变量总数：`NETCDF4_CLASSIC`（NetCDF-4 Classic 数据模型），共 **68 个变量**。
- 维度：

| 维度 | 长度 | 说明 |
|---|---:|---|
| `time` | 1（UNLIMITED 当前 1） | 样例当前时间片数 |
| `lev` | 47 | 垂直中层/模式层 |
| `ilev` | 48 | 垂直界面层 |
| `lat` | 91 | 约 -89.5° 到 89.5°（90° 跨度，91 点） |
| `lon` | 144 | 约 -180.0° 到 177.5°（357.5° 跨度，144 点） |
| `nb` | 2 | bounds 辅助维 |

- 水平网格对应约 **2°×2.5°、91×144 个格点，47 层**；如果目标运行不是这个网格/层数，不能直接照搬样例变量的 shape。
- 全局属性（原样值）：
  - `title = "GEOS-Chem diagnostic collection: Restart"`
  - `conventions = "COARDS"`，`format = "not found"`，`history = ""`，`ProdDateTime = ""`
  - `simulation_start_date_and_time = "2007-01-01 00:00:00z"`
  - `simulation_end_date_and_time = "2020-01-01 00:00:00z"`
  - `reference = "www.geos-chem.org; wiki.geos-chem.org"`

## 时间元数据：修改前必须核实的关键差异

- 文件名包含 `20130101_0000z`；`time:units = "minutes since 2013-01-01 00:00:00"`，`time:calendar = "gregorian"`，`time:long_name = "Time"`，`time:axis = "T"`。
- 实际坐标 `time` 的唯一样例值为 **`0.0`**（按 `time:units` 解释即 2013-01-01 00:00:00）。
- 但全局属性写的 `simulation_start_date_and_time` 是 **2007-01-01 00:00:00z**、`simulation_end_date_and_time` 是 **2020-01-01 00:00:00z**，与文件名/`time:units` 不是同一含义。它们可能记录原始母模拟的起止时间，而不是此 Restart 状态的时间原点；**不能仅凭文件名、全局起止属性或时间坐标名字判断状态有效时间**。
- 推荐修改参考（仅在用户于第6步确认修改方案后执行）：先读取目标运行的起始日期、Restart 输入要求和现场版本代码对 `time:units`/`time`/`calendar` 的解释；若用户要求以样例为底稿改成目标初始时刻，则先将参考文件**逐字节复制到获批的目标工作副本**（不改技能内参考文件），核实副本完整性；再在授权副本上按用户确认的方案只修改时间元数据（如 `ncatted -a units,time,m,c,"minutes since YYYY-MM-DD HH:MM:SS UTC" "$NEW_RESTART_COPY"`，具体单位/原点/时区格式以现场版本要求为准），重新读取 `time:units`、`calendar`、`time` 值及坐标/时间轴，验证变量数组数值除有意的时间元数据外未改变。日志简明记录关键属性旧值→新值、数组校验结果、修改目的和用户授权，无需逐文件哈希或完整过程转录。若需要更改变量集合、插值、重算或生成不同年份的物理状态，这超出单纯时间元数据校准，必须先向用户说明方案并在第6步确认，不得擅自操作。
- 如果目标运行要求的时间/层结/气象年份与本参考不同且不确定如何转换，暂停并向用户提出具体科学问题，不编造或盲改。

## 变量清单

### Hg 相关变量（40 个）

- **Hg 物种 Restart 变量（33 个 `SpeciesRst_*`）**：均为 `float32(time, lev, lat, lon)`，`units = "mol mol-1 dry"`，`averaging_method = "instantaneous"`，`long_name = "Dry mixing ratio of species <后缀>"`：
  `SpeciesRst_HgClO`, `SpeciesRst_HgBrO`, `SpeciesRst_HgOHO`, `SpeciesRst_PHg2Cl`, `SpeciesRst_PHg2OH`, `SpeciesRst_PHg2Br`, `SpeciesRst_PHg0`, `SpeciesRst_PHg2`, `SpeciesRst_Hg2STRP`, `SpeciesRst_Hg2ORGP`, `SpeciesRst_Hg2ClP`, `SpeciesRst_HgCl2`, `SpeciesRst_HgOHOH`, `SpeciesRst_HgOHBrO`, `SpeciesRst_HgOHClO`, `SpeciesRst_HgOHHO2`, `SpeciesRst_HgOHNO2`, `SpeciesRst_HgOH`, `SpeciesRst_HgClOH`, `SpeciesRst_HgClBr`, `SpeciesRst_HgClBrO`, `SpeciesRst_HgClClO`, `SpeciesRst_HgClHO2`, `SpeciesRst_HgClNO2`, `SpeciesRst_HgCl`, `SpeciesRst_HgBr2`, `SpeciesRst_HgBrOH`, `SpeciesRst_HgBrClO`, `SpeciesRst_HgBrBrO`, `SpeciesRst_HgBrHO2`, `SpeciesRst_HgBrNO2`, `SpeciesRst_HgBr`, `SpeciesRst_Hg0`

- **雪/海洋 Hg 储库化学状态（7 个 `Chem_*Hg*`）**：均为 `float32(time, lat, lon)`，`units = "kg"`：
  - `Chem_SnowHgLandStored` — `long_name = "Non-reducible Hg snowpack on land"`
  - `Chem_SnowHgOceanStored` — `long_name = "Non-reducible Hg snowpack on ocean"`
  - `Chem_SnowHgLand` — `long_name = "Reducible Hg snowpack on land"`
  - `Chem_SnowHgOcean` — `long_name = "Reducible Hg snowpack on ocean"`
  - `Chem_OceanHgP` — `long_name = "HgP ocean mass"`
  - `Chem_OceanHg2` — `long_name = "Hg(II) ocean mass"`
  - `Chem_OceanHg0` — `long_name = "Hg(0) ocean mass"`

### 其他 SpeciesRst 变量（11 个，非 Hg 物种但其 Restart 字段在样例中）

`SpeciesRst_CH4`, `SpeciesRst_CO`, `SpeciesRst_ClO`, `SpeciesRst_BrO`, `SpeciesRst_HO2`, `SpeciesRst_O3`, `SpeciesRst_NO`, `SpeciesRst_NO2`, `SpeciesRst_OH`, `SpeciesRst_Cl`, `SpeciesRst_Br`

这些同样为 `float32(time, lev, lat, lon)`；是否必须保留/初始化要按目标机制源码及 `HEMCO_Config.rc` / `HISTORY.rc` 的 Restart 配置核实，不能仅因样例有就默认全量照搬。

### 坐标、气象和辅助变量（17 个）

`time`, `lev`, `ilev`, `lat_bnds`, `lat`, `lon_bnds`, `lon`, `hyam`, `hybm`, `hyai`, `hybi`, `P0`, `AREA`, `Met_TropLev`, `Met_BXHEIGHT`, `Met_DELPDRY`, `Chem_KPPHvalue`

样例还包括 `P0`、`AREA`、混合坐标系数 `hyam/hybm/hyai/hybi`、边界 `lat_bnds/lon_bnds` 及 `Met_TropLev`、`Met_BXHEIGHT`、`Met_DELPDRY`、`Chem_KPPHvalue`。这些字段表明目标 Restart 的读取要求可能不止 Hg 物种浓度本身，具体以目标版本源码/配置确认。

## 读取参考的安全方式

- 该二进制是技能资源，只读使用，**不在技能目录内原地编辑**，也不把它放进仓库提交以外的任何运行目录当作已完成目标；需要检查时先 `ncdump -h` 或只读读取属性/维度，输出大文件前只提取需要的元数据。
- 运行时对目标 Restart 的任何复制、修改、保存都属于第6步的参数/文件改动：须先按技能确认路径与修改方案，只在授权的新副本修改，并在运行日志中简明记录复制/修改结果、关键属性旧值→新值、数组校验结果和目的，无需逐文件哈希或完整过程转录。禁止修改参考样例原始文件或旧参考运行。
- 推荐修改是否执行、目标文件路径、具体时间原点/值、要保留/调整哪些变量都要向用户展示并按步骤确认；本参考只帮助提出有依据的建议，不代替用户决定或真实运行验证。
