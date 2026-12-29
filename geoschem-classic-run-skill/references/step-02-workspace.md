# Step 2/8 — 确认工作区 (Confirm the workspace)

> 文件定位：本文件只服务第 2 步。使用前一步已完成且通过交接确认；本步结束前不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

第 1 步 SSH 已连接并获用户确认完成（或用户在本次启用中明确指定使用其刚确认的连接）。

## 本步细则

本步只确认服务器上的工作边界、目标目录和目录创建权限，**不创建目录，也不查找 GEOS-Chem**。沿用“一次只问一个当前未解决问题”的方式，依次解决两项：

  2. **Working scope:** Once the preceding step is resolved, ask only: “Which absolute server path is the authorized workspace boundary for this run?” If an example is needed, show a placeholder path with `<remote-work-root>`, never a guessed existing server directory. Do not yet survey inside it or propose a working root as if chosen. Show the scope for confirmation.
  3. **Existing/new directory and creation permission:** Ask only about the exact target: “Which existing directory should I use, or which full path do you allow me to create, if it does not yet exist?” Ask separately for creation permission if a new path is given but creation was not explicitly authorized. For example, a reply “use a new directory” does not itself authorize a proposed name: show that full path and request permission in the following single question. Local archive creation follows the same single-step gate when its destination must be chosen. Do not create folders or files to store a reply or begin initialization.

第 2 项若用户只回答“用新目录”或只给了目录名，先展示拟用的完整绝对路径，再单独问一句是否允许创建该完整路径（以及是否允许必要的中间父目录）。只读检查授权、登录授权都不等于建目录授权。

- **Paths belong to the user.** After read-only checks allowed within the confirmed scope (for example `id`, `pwd`, `$HOME`, `df -h`), show what the server reports **without selecting it as the working root**. Ask the user to choose an absolute remote experiment root or reference run for this task; offer only an example per your user's language: «请确认这台服务器上用于本次 GEOS-Chem 的工作根目录或参考运行目录（绝对路径）。如果希望我用一个候选目录，可以先与您确认权限范围；在您确认之前我不会选定该目录，也不会在服务器上搜索源码或写入文件。» Do not infer consent from `$HOME`, a default directory or a plausible example. The same confirmation applies to any new working/run/build/output or reference path. Before using a write target, show the full path and what it is; obtain approval for that path. Candidate paths, relative directory names and an existing `CodeDir` link are not a substitute for approval of the intended location. **登录成功或只读查看不能代替路径选择。**

After this activation's login method and working scope are confirmed, read-only identity/resource checks may run on the server (for example `df -h`), along with bounded inspection inside that confirmed scope (including `pwd`/`$HOME` there). These describe the connection; they do **not** confirm an experiment root or permission to create folders. Even if the user asked for login using an environment or session helper, that approval covers authentication only, not choosing or creating any path. The following inspection and `createRunDir.sh` commands are remote commands, not operations of the local login shell.

本步允许的远程只读核实仅限：对用户刚给出的具体边界或具体候选路径做存在性/权限检查（如 `test -d`、`ls -ld` 针对该命名路径）和磁盘空间 `df -h`。**禁止**在本步用 `find` 或遍历搜索 `createRunDir.sh`、`geoschem_config.yml`、`GCClassic` 或本地/远程模型安装；模型查找属于第 3 步。候选路径只可列出供用户选择，用户未确认前不得采用。

## 完成判定与交接（必须满足后才进入下一步）

- 用户已明确确认：① 本次授权的远程工作区绝对路径边界；② 要使用的已有目录的精确完整路径，或允许创建的精确完整新路径；③ 若为新路径，已明确授权创建该路径（仅给路径名或同意父目录不算）。
- 本步没有创建任何本地或远程目录/文件，没有开始 GEOS-Chem 搜索。
- 报告“第 2 步工作区与目录授权已确认”，指出下一步是“3 寻找 GEOS-Chem”。等用户确认后，下一轮先用 `read` 读 `references/step-03-find-geoschem.md`。

交接汇报格式（使用用户当前语言）：明确写出 `当前步骤：2/8 确认工作区`、本步已核实的证据、仍待确认的事项，以及下一步名称。未满足完成判定或未取得下一步许可时停在本步，不要提前读取或执行下一步。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
