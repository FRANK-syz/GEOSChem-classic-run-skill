# Step 1/8 — 连接服务器 (Connect to the server)

> 文件定位：本文件只服务第 1 步（序列起点）。本步完成并通过交接确认前，不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

本文件为序列起点。每次新启用都从第 1 步开始；只有当前会话中第 1 步已在此前完成并获用户确认时，才按已确认进度继续，不得跳过未完成的第 1 步。

## 本步细则

本步负责：确定服务器与 SSH 登录方式并建立 SSH 连接，确认服务器身份；连接成功后立即在服务器上执行 `pwd` 和 `ls`，把当前登录路径和该目录的 `ls` 结果返回给用户；并在本步建立、追加本任务的本地持续修改日志首条记录。每次新启用都重新确认登录方式，不因以前连过同一台服务器就静默复用。

- **第一个问题只问登录：** 用用户当前语言只问当前未解决的一项，例如：«这次使用哪台服务器，您希望用哪种 SSH 登录方式？» 不要同时问工作区、目录或创建权限。如果用户选择登录范例交接，提供下面的登录范例并说明字段，等用户填写保存并确认填完后返回本地路径；如果用户选择其他允许的方式，在后续单独问题中只补充该方式缺少的登录信息。绝不要把口令放进自动生成的确认选项，也不要把凭据当作登录方式列表。

- **Login handoff first.** When the remote server is unknown or connection details are not already confirmed for this task, offer the [login profile example](../templates/ssh-login.example.json) for the user to copy or fill at a path the user controls. The agent writes no real credential profile and does not fill a password, private key or passphrase through chat. Reply in the user's current language with the template path and a short explanation of fields, then pause to let the user finish the file and tell you its local path. Example (Chinese): «请将 [登录模板](../templates/ssh-login.example.json) 另存为本机副本，填写 SSH 主机、账号和端口。使用密码时填 `password`；使用私钥时在 `key` 填本地私钥路径，`password` 留空。需要时填写 `key_passphrase` 或 `known_hosts`；密码与私钥二选一。将填写好的私人副本保存为受文件权限保护的 JSON，并把保存后的本地路径告诉我；不要将密码或私钥口令贴到聊天里。确认文件填写完毕后，我再读取并连接服务器。»
- **Read only the returned profile, not credentials elsewhere.** On the user's reply, read the named file and validate the connection fields in the helper. Reuse this connection within the task; do not search for other SSH files, local model installations or keys. For a new host without a confirmed key, ask the user to independently verify the fingerprint before any opt-in.

Offer [the login example](../templates/ssh-login.example.json) at initialization as described in remote-first initialization. The user owns the filled copy; keep blank optional fields unless needed, never assume a password/key from optional fields both being blank. The agent validates the profile and uses Python's `stdin` connection option, not a command argument, stdout or a network/chat upload for the profile. Example fields: `host` is your server DNS name or IP; `port` is SSH port (normally 22); `user` is your SSH account; use `password` **or** local private-key path in `key` (clear the other); optional `key_passphrase` protects that key and `known_hosts` supplies a trusted hosts file. Neither secret files nor filled profiles go in argv, a shell profile, Git or chat. Run the example below only after the user supplies the completed file path.

```bash
python <skill-dir>/scripts/ssh_exec.py --timeout 60 --stdin -- "pwd; ls"
```

If tooling cannot inherit stdin, an orchestrator can open the returned file as a child-only stream, for example `with open(path, "rb") as profile_stream:` and `Popen([..., "--stdin", "--", "pwd; ls"], stdin=profile_stream, stdout=PIPE, stderr=PIPE)`; read both pipes concurrently (such as via `Popen.communicate`) without logging their raw contents. This is an execution example, not an instruction to open a credential file before the user replies. The command runs on the intended remote server, **not on the agent's local shell**. The helper maintains one SSH connection for commands in one invocation; later helper calls reuse the validated local profile path for this task. The helper contains no connection defaults and never stores credentials; `--help` lists its options. `--stdin` must not be combined with environment-trust opt-ins. The lower-level `GC_SSH_*` interface is for an already-managed environment or explicit per-run opt-in after fingerprint confirmation, not the normal profile intake. Existing SSH/Paramiko clients are fine if the same profile handoff, privacy and trust checks apply. Do not borrow the user's existing SSH agent or `~/.ssh/config` for this workflow. Diagnose authentication/fingerprint/network failure separately from GEOS-Chem configuration.

本步连上后，先通过 SSH 在服务器上确认认证和身份（如远程 `id`），然后**在登录后的当前目录立即远程执行 `pwd; ls`**（若用上述 `--stdin` 示例，该命令已在连接后一并执行；若用其他允许的登录方式，则在该已建立的服务器会话里执行 `pwd; ls`）。把远程返回结果完整呈现给用户：

- **服务器当前登录路径**：给出远程 `pwd` 输出的完整绝对路径（不要把本机路径或 `$HOME` 猜测值当作 `pwd` 结果）。
- **该路径下的 `ls` 结果**：用代码块**原样、完整**贴出远程 `ls` 的逐行输出，供用户看到该目录下的文件夹名和文件名；不要只概括成“有几个目录/若干文件”而省略原输出。若 `ls` 退出码为 0 且没有任何输出，明确写“该目录为空（`ls` 无输出）”；若 `ls` 报错，原样报告错误原因，不得伪造目录列表。

本地只允许读取用户返回的登录文件（由 helper 通过 stdin 读取）、用 `read` 工具读取本 skill 自身的规则文件，以及写入本次启用中用户明确批准的本地日志文件（仅限追加到该获批日志/证据目录，见下）。**不要**在本机执行 `ls`、`Get-ChildItem`、`find`、`glob`、工具链、WSL 或本地 GEOS-Chem 环境检查。服务器上的这个 `ls` 仅限登录当前目录的一层非递归列表：不要 `cd` 进入子目录、不要 `ls -R` 或 `find`，也不要借这个机会查找 GEOS-Chem 源码、配置或模型文件。远程 `pwd`/`ls` 结果只是返回给用户参考的连接现场信息，**不会自动被选为第 2 步的工作区**，第 2 步仍需用户另行明确确认。

### 建立并追加本次运行的持续日志（本步收尾，必须完成）

登录问题解决后，单独询问用户本任务日志的本地存放位置与写入权限：«请指定本机保存本任务持续修改日志的位置（目录或文件；若给目录，我会在其中使用 `modification-log.md` 和 `changes.tsv`）。如果该位置不存在，是否允许我创建？如果已有日志文件，是否允许我只做追加？» 用户可用完整路径或相对/模糊描述；按用户描述在本机解析出完整路径并展示确认，不得自行选择桌面、工作区或别的默认目录，不得覆盖已有文件。若用户拒绝或未提供可写位置，如实说明日志尚未写入，本步不算完成，先请用户确定；不能把日志写到未授权位置。

在获批位置创建/打开 UTF-8 追加日志并写入首条 `Step 1/8 连接服务器` 记录：UTC 时间、登录成功与服务器身份确认结果、用户启动时给出的方案要点摘要（如有，供第3步逐项研判）（**绝不写口令、私钥、口令短语或登录文件内容**）、执行的只读命令 `pwd; ls` 及完整输出、只读查看过的文件（登录配置仅记用途，不记内容）、明确写出“本步未修改任何服务器模型/数据/配置文件或本地业务文件；本地只做了获批日志的创建/追加”。随后读回确认该条记录可读。日志本身的追加是记录载体，不需在日志内递归记录其自身字节变化。

## 完成判定与交接（必须满足后才进入下一步）

- SSH 认证已在本次启用中成功建立，远程服务器身份已核实；登录文件路径/其他登录方式在本步有效。
- 已在服务器登录目录远程执行 `pwd` 和 `ls`，且本步回复中**已经返回**服务器当前登录的完整绝对路径和该路径下完整的 `ls` 原样结果（或明确标注 `ls` 退出码 0 的空目录结果）。若 `pwd`/`ls` 未执行或报错导致结果未返回，本步尚未完成，先向用户报告原因，不要直接请求进入第 2 步。
- 已完成本步持续日志：用户明确批准本地日志位置/创建或追加权限，首条 `Step 1/8` 记录已追加并读回确认，写明只读操作与零模型/业务文件改动；未把任何凭据写入日志。
- 未读取或搜索本机模型/环境，未替用户选定工作区，未读取 `step-02-workspace.md`。
- 向用户报告连接已确认、登录路径和 `ls` 结果已返回，并告知持续日志已写入（给出日志路径与首条记录），用一句话指出下一步是“2 确认工作区”（可提示用户接下来告知要用哪个路径，但第 1 步不替他选定）。等用户确认本步完成或明确说“继续/下一步”后，下一轮先用 `read` 读 `references/step-02-workspace.md` 再开始第 2 步。

交接汇报格式（使用用户当前语言）：在回复末尾固定给出两部分——① `当前步骤：1/8 连接服务器` 及本步已核实的证据、完成状态和仍待解决的事项；② `下一步将要做什么`：下一步是 **2 确认工作区**。它将会做：向你确认工作区位置（会带上“GEOS-Chem 模型位置”括号提示，接受路径、名称、序号或模糊描述，运行目录建/用选择不在第2步提前决定：若方案无需改源码则第3步末确认，若实改源码则第4步收尾确认）。 需要你确认或提供：告诉我工作区（GEOS-Chem 模型位置）的大致位置，并对解析出的完整路径回“对/第 N 个”确认。 在你确认或明确回复“继续/下一步”之前，我不会读取下一步文件，也不会执行上述动作。 若本步尚未完成，则写清本步还差什么，并说明完成本步后将进入的下一步动作（仍须先完成本步并获你确认）。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
