# Step 5/8 — 编译 (Compile)

> 文件定位：本文件只服务第 5 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 4 步源码状态已定型并获用户确认（含已确认的零源码改动情形），目标源码副本和 build 路径明确。

## 本步细则

本步只编译和安装。开始前确认本步使用的 `build` 目录：如果它需要新建而第 2/3 步尚未明确批准创建该精确路径，先显示完整路径并单独取得创建许可，不要通过 `cmake`、`make` 或脚本隐式建未授权文件夹。


Use the new run's independent `build` and verified environment. Read relevant `CMakeCache.txt`/loaded modules; ensure actual libraries match compiler/ABI and NetCDF-Fortran/HDF5 prerequisites. Stale caches can bind an unintended Conda NetCDF even when the requested prefix was supplied. Confirm `Found NetCDF:` in configure output and cache paths; do not stop at “configuration succeeded”.

Typical command for this workflow's GEOS-Chem 14.1.1 environment after discovering exact values (not site defaults):

```bash
cd "$RUN_DIR/build"
cmake ../CodeDir -DRUNDIR=.. -DMECH=<MECH> \
  -DCMAKE_PREFIX_PATH="<NETCDF_PREFIX>;<HDF5_PREFIX>"
make -j<jobs>
make install
```

Verify real compiler/options/MPI-OpenMP configuration from the live cache/reference; match requested mechanism and new `RUNDIR`. Check fresh build state/messages, **each** command's exit status and last errors, save logs in the new build. A tool timeout or disconnect is not proof of termination; inspect running processes before retrying. Only clean a proven newly created run's own build and only within authorized cleanup scope. Never clean source/reference/root or alter unrelated caches. If needed ask for missing libraries/compiler; never install globally without consent.

Check installed `gcclassic` is executable and linked; `ldd ./gcclassic` has no `not found` (no output for a static binary is not a failure). Confirm relevant cache/build metadata. Never run the full scientific simulation interactively outside the scheduler as a build test.

这里的 `-DMECH` 等仅是生成可执行文件所需的编译参数；`geoschem_config.yml`、`HISTORY.rc`、`HEMCO_Config.rc` 等运行科学参数的配置属于第 6 步，本步不要提前改或提交作业。

## 完成判定与交接（必须满足后才进入下一步）

- CMake 配置、`make`、`make install` 各自退出码均已检查且无失败；编译日志保存在获准的新 build 目录。
- 已验证安装的 `gcclassic` 可执行且动态库解析无 `not found`，`Found NetCDF` 等缓存路径与选定工具链一致。
- 未把完整模型放到调度器外试跑，未进入第 6 步参数配置。向用户报告编译结果，等用户确认后再用 `read` 读 `references/step-06-configure.md`。

交接汇报格式（使用用户当前语言）：明确写出 `当前步骤：5/8 编译`、本步已核实的证据、仍待确认的事项，以及下一步名称。未满足完成判定或未取得下一步许可时停在本步，不要提前读取或执行下一步。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
