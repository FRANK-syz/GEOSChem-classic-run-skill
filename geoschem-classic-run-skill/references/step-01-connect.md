# Step 1/8 — 连接服务器 (Connect to the server)

> 文件定位：本文件只服务第 1 步（序列起点）。本步完成并通过交接确认前，不要读取后续步骤文件，也不要执行后续步骤的动作。

## 进入本步的前提

本文件为序列起点。每次新启用都从第 1 步开始；只有当前会话中第 1 步已在此前完成并获用户确认时，才按已确认进度继续，不得跳过未完成的第 1 步。

## 本步细则

本步只做一件事：确定服务器与 SSH 登录方式并建立 SSH 连接，确认服务器身份。每次新启用都重新确认登录方式，不因以前连过同一台服务器就静默复用。

- **第一个问题只问登录：** 用用户当前语言只问当前未解决的一项，例如：«这次使用哪台服务器，您希望用哪种 SSH 登录方式？» 不要同时问工作区、目录或创建权限。如果用户选择登录范例交接，提供下面的登录范例并说明字段，等用户填写保存并确认填完后返回本地路径；如果用户选择其他允许的方式，在后续单独问题中只补充该方式缺少的登录信息。绝不要把口令放进自动生成的确认选项，也不要把凭据当作登录方式列表。

- **Login handoff first.** When the remote server is unknown or connection details are not already confirmed for this task, offer the [login profile example](../templates/ssh-login.example.json) for the user to copy or fill at a path the user controls. The agent writes no real credential profile and does not fill a password, private key or passphrase through chat. Reply in the user's current language with the template path and a short explanation of fields, then pause to let the user finish the file and tell you its local path. Example (Chinese): «请将 [登录模板](../templates/ssh-login.example.json) 另存为本机副本，填写 SSH 主机、账号和端口。使用密码时填 `password`；使用私钥时在 `key` 填本地私钥路径，`password` 留空。需要时填写 `key_passphrase` 或 `known_hosts`；密码与私钥二选一。将填写好的私人副本保存为受文件权限保护的 JSON，并把保存后的本地路径告诉我；不要将密码或私钥口令贴到聊天里。确认文件填写完毕后，我再读取并连接服务器。»
- **Read only the returned profile, not credentials elsewhere.** On the user's reply, read the named file and validate the connection fields in the helper. Reuse this connection within the task; do not search for other SSH files, local model installations or keys. For a new host without a confirmed key, ask the user to independently verify the fingerprint before any opt-in.

Offer [the login example](../templates/ssh-login.example.json) at initialization as described in remote-first initialization. The user owns the filled copy; keep blank optional fields unless needed, never assume a password/key from optional fields both being blank. The agent validates the profile and uses Python's `stdin` connection option, not a command argument, stdout or a network/chat upload for the profile. Example fields: `host` is your server DNS name or IP; `port` is SSH port (normally 22); `user` is your SSH account; use `password` **or** local private-key path in `key` (clear the other); optional `key_passphrase` protects that key and `known_hosts` supplies a trusted hosts file. Neither secret files nor filled profiles go in argv, a shell profile, Git or chat. Run the example below only after the user supplies the completed file path.

```bash
python <skill-dir>/scripts/ssh_exec.py --timeout 60 --stdin -- "id; hostname"
```

If tooling cannot inherit stdin, an orchestrator can open the returned file as a child-only stream, for example `with open(path, "rb") as profile_stream:` and `Popen([..., "--stdin", "--", "id; hostname"], stdin=profile_stream, stdout=PIPE, stderr=PIPE)`; read both pipes concurrently (such as via `Popen.communicate`) without logging their raw contents. This is an execution example, not an instruction to open a credential file before the user replies. The command runs on the intended remote server, **not on the agent's local shell**. The helper maintains one SSH connection for commands in one invocation; later helper calls reuse the validated local profile path for this task. The helper contains no connection defaults and never stores credentials; `--help` lists its options. `--stdin` must not be combined with environment-trust opt-ins. The lower-level `GC_SSH_*` interface is for an already-managed environment or explicit per-run opt-in after fingerprint confirmation, not the normal profile intake. Existing SSH/Paramiko clients are fine if the same profile handoff, privacy and trust checks apply. Do not borrow the user's existing SSH agent or `~/.ssh/config` for this workflow. Diagnose authentication/fingerprint/network failure separately from GEOS-Chem configuration.

本步连上后只通过 SSH 在服务器上确认认证和身份（例如远程 `id; hostname` 输出）。本地只允许读取用户返回的登录文件（由 helper 通过 stdin 读取）以及用 `read` 工具读取本 skill 自身的规则文件。**不要**在本机检查目录、`Get-ChildItem`、`find`、`glob`、工具链、WSL 或本地 GEOS-Chem 环境；也不要在服务器上搜索工作区或模型文件。远程 `pwd`/`$HOME` 只是连接信息，不是第 2 步工作区的授权。

## 完成判定与交接（必须满足后才进入下一步）

- SSH 认证已在本次启用中成功建立，远程服务器身份已由用户核实或确认；登录文件路径/其他登录方式在本步有效。
- 未读取或搜索本机模型/环境，未开始确认工作区，未读取 `step-02-workspace.md`。
- 向用户报告连接已确认，并用一句话指出下一步是“2 确认工作区”。等用户确认连接结果或明确说“继续/下一步”后，下一轮先用 `read` 读 `references/step-02-workspace.md` 再开始第 2 步。

交接汇报格式（使用用户当前语言）：明确写出 `当前步骤：1/8 连接服务器`、本步已核实的证据、仍待确认的事项，以及下一步名称。未满足完成判定或未取得下一步许可时停在本步，不要提前读取或执行下一步。若发生上下文压缩导致规则记忆不清，先用 `read` 重读 `SKILL.md` 和本文件。
