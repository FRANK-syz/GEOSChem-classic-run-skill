# Step 4/8 — 修改源代码 (Modify source code)

> 文件定位：本文件只服务第 4 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 3 步已完成并获用户确认：源码、数据和参考路径明确，目标运行目录已确定。

## 本步细则

本步只处理源代码是否需要修改及已授权源码副本的修改。先确认目标运行所用的源码副本身份（解析 `CodeDir` 符号链接、确认真实路径与是否共享），再与用户明确本步的改动目标；用户未给具体改动目标时先问清楚，不要自行发明源码改动。

Source change itself belongs to **step 4**, not the initial find or the final parameter step. When the user authorizes that step, read the affected code and its context in the run's source copy; present proposed file(s), scope and reason. Never silently alter a reference/shared original. For an approved fix on the new copy, read the entire block, use a minimal precise patch/temp+atomic replacement/readback, and preserve evidence of original and final. Re-read files before further edits if they may have changed. If no source edit is needed don't invent one; show requested parameters remain for step 6. If code changes are proposed after a prior compile/submission, pause for authorization and record a separate change; do not assume permission to build or resubmit.

- 若 `CodeDir` 指向共享源码或原始参考源码，**不得**直接修改。需要改代码时，提出一个隔离的新源码副本的精确完整路径，先取得该路径及创建权限的明确授权，再复制和修改。
- 修改前列出拟改文件、具体段落、理由和预期影响，取得对“这个新副本做这些改动”的明确许可。只做最小精确修改（临时文件 + 原子替换或直接精确补丁），改后重新读取核对，保存修改前后内容与哈希证据。
- 若本实验**不需要修改源代码**，明确写出“第 4 步结论：无需修改源代码（0 处源码内容改动）”并附源码基线快照/哈希证据；这是完全有效的本步结果，绝不能为了走完流程而制造改动。
- 本步不编译（第 5 步），不改 `geoschem_config.yml`、`HISTORY.rc` 或 `HEMCO_Config.rc` 的科学运行参数（第 6 步），也不提交作业。若编译或运行后期才发现需要改源码，也先停下取得授权并记录为单独变更，再按顺序处理受影响的后续步骤。

## 完成判定与交接（必须满足后才进入下一步）

- 源码状态已定型：已授权修改均已写入并读回核对、有修改前后证据；或已明确记录“0 处源码改动”及基线哈希。
- 参考源码和共享原始资产未被未授权改动；未在本步编译或写运行参数。
- 向用户说明第 4 步结论（具体改了什么，或无需修改），请用户确认进入第 5 步“编译”。确认后先用 `read` 读 `references/step-05-compile.md`。

交接汇报格式（使用用户当前语言）：明确写出 `当前步骤：4/8 修改源代码`、本步已核实的证据、仍待确认的事项，以及下一步名称。未满足完成判定或未取得下一步许可时停在本步，不要提前读取或执行下一步。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
