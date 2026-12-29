---
name: geoschem-classic-run-skill
description: "On-demand, language-independent activation for GEOS-Chem / GEOS-Chem Classic simulation runs in any language, including English, Chinese, mixed-language messages and requests carried over from earlier turns. Load only when the user wants to set up, run, rerun, configure, compile, submit, monitor, reproduce or troubleshoot a GEOS-Chem / GEOS-Chem Classic simulation: e.g. “run a GEOS-Chem simulation”, “set up a new GEOS-Chem run”, “reproduce the previous run with a new job name”, “change the Hg run Restart interval”, “why did gcclassic crash?”, “check my simulation job”, “运行 GEOS-Chem 模拟”, “新建实验”, “沿用刚才设置再跑一次”. Also applies when earlier context identifies the model and the user says only “run it again”, “change the job name”, “check the run”, or “save a local change log after it succeeds”. Domain files or tools such as geoschem_config.yml, HISTORY.rc, HEMCO_Config.rc, GCClassic, gcclassic may identify a run request, but filenames or historical mentions alone do not activate this skill. Do NOT load for literature or algorithm discussion, unrelated code development, ordinary SSH/Paramiko/CMake/Slurm/NetCDF work, skill maintenance, or generic requests merely mentioning a previous simulation. Use the language of the user's current request; keep answers, questions, logs and confirmation prompts in that language."
metadata:
  activation: "topic-gated by the model; not a hard keyword hook or translation layer"
  topic: "GEOS-Chem simulation run lifecycle"
  language: "user-language, including English and Chinese; language-independent triggers"
---

# GEOS-Chem Classic remote run workflow

## When to load

Use this skill when the user wants to set up, run, rerun, configure, compile, submit, monitor, reproduce or troubleshoot a **GEOS-Chem / GEOS-Chem Classic** simulation, in Chinese, English or any other language. Reply, ask questions and write confirmation prompts in **the user's current language**. Do not load for pure literature discussion or generic non-GEOS-Chem SSH/CMake/Slurm work.

## File-based stepwise workflow (hard loading rule)

Fixed order: **1 连接服务器 → 2 确认工作区 → 3 寻找 GEOS-Chem → 4 修改源代码 → 5 编译 → 6 配置参数 → 7 提交作业 → 8 检查任务**.

This skill uses **file-level weak stepwise injection**. Do not rely on remembered details from another run or on having read all steps earlier.

1. **Read only the current step's file before acting.** At activation, and before starting any step's work, use the **`read` tool** on exactly one current-step file from the table below (path is relative to this skill's directory, which is `skill_resources` base directory). Use `read`, not another `skill` call and not shell `cat`/`type`. Do **not** preload or read later step files "for reference"; read the next file only after the current step's completion gate below is satisfied. `read` returns full step files without tool-output middle omission.
2. **Previous step must finish before the next step runs.** Do not execute any command, edit or write belonging to step N while an earlier step's completion gate is unmet or unconfirmed. At the end of a step, report its verified evidence and completion result and **pause for the user** to confirm completion / proceed (or for the specific decision still missing in that step). A user's explicit reply confirming completion or saying "继续/下一步" satisfies the turn gate for that next step. Never skip over an incomplete earlier step to execute later work; even a read-only inspection of a named later state must stay inside already confirmed remote scope and return to the earliest incomplete step before any write, edit, compile, configure or submit.
3. **One current step per turn by default.** Do not bundle login + workspace search + source edit, or edit + compile + configure + submit, in one turn on your own initiative. Within step 1 and step 2, still ask pending confirmation items **one question at a time** unless the user's own reply already supplies several answers together (never re-ask what the user already answered explicitly in this activation).
4. **Track and re-anchor state.** End each turn's report with `当前步骤：N/8 <中文步骤名>` and what is needed to finish it. If context was compacted, summary-only, or you are unsure which step you are on, use `read` on this `SKILL.md` and on the current step file before any remote or local action.
5. **Troubleshooting never jumps the order.** Only when a concrete error occurs inside the current step, you may use `read` on `references/troubleshooting.md` (use `offset`/`limit` for the relevant section). Diagnosing an error does not authorize local model searches, editing code in the wrong step, compiling, creating folders or resubmitting.

| Step | Name | File to read with `read` at step entry |
|---|---|---|
| 1 | 连接服务器 (Connect to the server) | `references/step-01-connect.md` |
| 2 | 确认工作区 (Confirm the workspace) | `references/step-02-workspace.md` |
| 3 | 寻找 GEOS-Chem (Find GEOS-Chem) | `references/step-03-find-geoschem.md` |
| 4 | 修改源代码 (Modify source code) | `references/step-04-edit-source.md` |
| 5 | 编译 (Compile) | `references/step-05-compile.md` |
| 6 | 配置参数 (Configure parameters) | `references/step-06-configure.md` |
| 7 | 提交作业 (Submit the job) | `references/step-07-submit.md` |
| 8 | 检查任务 (Check the task) | `references/step-08-checks.md` |

## Global rules that apply in every step (even before reading a step file)

1. **Remote runtime, never local-model discovery.** The simulation runs on the SSH server the user designates in this activation, never by default on the machine hosting the agent. Before remote login and user-confirmed workspace scope, do **not** use local cwd, `ls`, `Get-ChildItem`, `find`, `glob`, `pwsh` or environment probes to look for GEOS-Chem, mercury/Hg mechanisms, compilers, data, WSL or a runnable local model. Never fall back to local work if login or a path decision is missing or fails; report the blocker and ask. The **only** permitted local file operations before remote confirmation are: reading the user's returned private login profile through the SSH helper, and reading this skill's own files with `read` (`SKILL.md` and the current `references/step-*.md`).
2. **Fresh per-activation login and scope confirmation.** A new skill activation re-confirms the server and login method (step 1), then the absolute remote workspace boundary, exact existing/new target directory and explicit creation permission (step 2), one unresolved item per question. Earlier runs, old profiles, `$HOME`/`pwd` output, candidate paths and relative names do not substitute for today's confirmation. If the user voluntarily gives multiple complete decisions in one reply, verify and honor them without redundant re-asking.
3. **Private credentials.** Never ask users to paste passwords or private-key passphrases into chat. Offer the [login profile example](templates/ssh-login.example.json) for private local copy/fill; read only the returned path via the helper's `--stdin` mode. Password and private key are mutually exclusive. Never put secrets in argv, environment dumps, logs, skills, Git or reports. Unknown host fingerprints must be independently verified by the user before any explicit trust opt-in; do not borrow local SSH agents, `~/.ssh/config` or unrelated keys.
4. **Explicit permission for every new directory, local or remote.** Giving a path for inspection is not creation permission. Do not implicitly create workspace, run, build, output, log, temp, staging or post-success archive folders via commands, scripts, CMake or helpers. If a needed parent/subfolder was not authorized, stop and ask for that exact full path. Do not auto-reroute to another directory, delete/recreate an existing target, edit reference runs or mutate shared `CodeDir` source without specific authorization.
5. **Scoped writes and verified facts.** Source edits (step 4) happen only on an authorized isolated copy with before/after evidence, and are skipped explicitly when unneeded. Configuration (step 6) never overrides user choices; periodic Restart interval must be explicitly chosen by the user. Submission (step 7) runs `sbatch` **at most once** and only with explicit submission authorization. PENDING, RUNNING, a receipt or initial log lines are not success. Only verified normal completion (COMPLETED, exit `0:0`, no fatal error, expected outputs) permits the post-success local archive in step 8, at a user-approved local destination. "Same as before" never waives fresh login, path or directory confirmation. A timeout or dropped connection is not proof an action stopped: inspect remote processes, files and scheduler before retrying, and never blindly repeat a mutation.

Templates and scripts are read or used **only when the current step file instructs it**: `templates/ssh-login.example.json` in step 1, `scripts/ssh_exec.py` for SSH operations, `templates/slurm.sh.tmpl` in step 7.
