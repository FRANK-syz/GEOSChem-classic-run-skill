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

Use this skill when the request concerns **setting up, running, rerunning, configuring, compiling, submitting, monitoring, reproducing or troubleshooting a GEOS-Chem / GEOS-Chem Classic simulation**. Apply that condition semantically in English, Chinese, mixed-language chat or any other user language. Examples are “run GEOS-Chem using the previous settings”, “create a new run directory with job name …”, “change the Restart interval”, “why did my gcclassic job crash?” and corresponding Chinese requests. With earlier context identifying the model and job, short follow-ups such as “run it again”, “change the job name”, “check the run” or “save the edit log after it finishes” are relevant too.

Do not require the software name or fixed Chinese keywords in a follow-up when the target is unambiguous from the conversation. Do not load for literature, algorithms, unrelated source reading/development, generic SSH/Paramiko/CMake/NetCDF/Slurm administration, skill maintenance, or a historical mention alone. No SSH session, server-side hooks or external tools are needed just to match the topic.

Match requests to this workflow in their original language rather than assuming an English version of the skill exists. **Reply, ask questions and expose generated logs/confirmation in the user's current language** (English for an English request; Chinese for a Chinese request); honor an explicitly requested other language. Retain original variable names, filenames, values and quoted messages. This is model-side language matching, not an automatic translation engine or a guarantee of multilingual encoding support. If the request names GCHP or another non-Classic model, check applicability before applying Classic commands and restart mechanics.

This workflow turns a **new, isolated GEOS-Chem Classic simulation on a user-designated server cluster** into an auditable run. The default runtime is the server explicitly confirmed for this activation, not the machine hosting the agent. After a verified successful run, retain the complete parameter/change evidence in a **local modification log** and ask for user confirmation. Skills contain placeholders, never host credentials, personal absolute paths, actual node names or previous task job settings.

## Ordered conversation workflow

In addition to the required confirmations, **when engaged in GEOS-Chem setup through this skill, follow this fixed order and advance one relevant step per turn**. After each step, report its actual outcome and identify the next step; do not start the next step until the user proceeds or explicitly requests a specific already-ordered later step. This is a conversational workflow, not a guarantee of OS- or browser-level popups or background execution.

1. **Connect to the server.** Ask for the login method in a single prompt; use the user's reply to establish the SSH connection. Confirm the connection result without revealing credentials. Do not search for local model files or open a workspace during this step.
2. **Confirm the workspace.** After connection, ask for the absolute server workspace boundary and then the intended existing directory or the full new path with explicit creation permission. Only later create a missing directory if that exact path and creation were approved. Do not find GEOS-Chem before this confirmation.
3. **Find GEOS-Chem.** Within the confirmed workspace only, inspect the Classic source, data and setup. Report exact paths. Establish initial runtime/build directories only within the confirmed scope and on authorized creation; don't cross into source edits yet.
4. **Source-code modification.** Read the proposed implementation and show the exact file(s), purpose and planned edits. Only modify the newly authorized source copy when authorized, preserve the original and keep before/after evidence. If no code change is needed, say so and don't manufacture an edit. Editing code outside an explicitly authorized copy is not permitted.
5. **Compile.** After the intended source state is settled, use the run's own build directory, verify the compiler/libraries, then compile and install. Check exit codes, linkage and actual executable; report errors before configuration. Don't compile to mask unfinished requested source work.
6. **Parameter configuration.** Configure the confirmed mechanism/met/grid/dates, HEMCO options and restart input, HISTORY diagnostics, and user-approved periodic Restart interval in the authorized run. Do not submit before settings are verified and the preparation script is reviewed.
7. **Submit the job.** Confirm the job name/partition/resources and launch script in the authorized existing/new run directory, request submission authorization if needed, submit once and capture the ID. Do not start phase 8's delayed checks as independent background tasks.
8. **Task checks.** Follow the 5-second quick error check, early feedback on confirmed failure, then the 30-second runtime check when no blocker; report progress, error evidence or a measured ETA. After a job is verified successfully completed, complete the post-success local evidence/log step (below) with user confirmation when its destination and creation are authorized. Further monitoring stays in this step.

Individual stage switches don't lift the hard constraints: per-activation confirmation of login/workspace/explicit new directories, consent before writes or resubmission, actual verification, and the post-success local record still apply. Already completed/confirmed steps may be reused within the same activation; a user's explicit request to inspect a failed later step may start directly there without redoing or submitting unrelated work, clearly reporting the selected step. On an unexpected blocker within a step, report that step's evidence and pause rather than silently jumping ahead. The English and Chinese stage names should match the user's language.

### Remote-first initialization

- **Every newly activated run must confirm login, workspace and directory creation one question at a time.** In the user's language, ask only the current pending item; don't show a multi-question checklist or ask login, workspace and creation permission together. After a reply, check that item, then present just the next unresolved item. Confirmations may be sequential tool-native prompts or a numbered assistant message with a single item. One stage resolves before moving on; skip already answered items rather than re-asking. Before all required confirmations and any remote inspection/write/compile/submit, these are the only questions:
  1. **Login:** “Which server should I use, and which SSH login method do you want to use?” If the user chooses the profile handoff, give the [login profile example](templates/ssh-login.example.json), a short field explanation and pause to wait for its path. If the user chooses another permitted method, ask for only that method's missing connection details in a later single prompt as needed. Never put user secrets into an automatically generated confirmation field; credentials are not a list of login-method choices.
  2. **Working scope:** Once the preceding step is resolved, ask only: “Which absolute server path is the authorized workspace boundary for this run?” If an example is needed, show a placeholder path with `<remote-work-root>`, never a guessed existing server directory. Do not yet survey inside it or propose a working root as if chosen. Show the scope for confirmation.
  3. **Existing/new directory and creation permission:** Ask only about the exact target: “Which existing directory should I use, or which full path do you allow me to create, if it does not yet exist?” Ask separately for creation permission if a new path is given but creation was not explicitly authorized. For example, a reply “use a new directory” does not itself authorize a proposed name: show that full path and request permission in the following single question. Local archive creation follows the same single-step gate when its destination must be chosen. Do not create folders or files to store a reply or begin initialization.

  This flow repeats for each fresh activation even when earlier tasks used the same server or paths; an earlier run, existing profile, connection success or read-only result does not replace today's answer. A later reply that voluntarily gives several details/approvals at once may satisfy multiple items; don't repeat them or withhold previously confirmed steps merely to force redundant replies. Temporary or auxiliary directories created by shared tools or helpers also need the user's applicable creation approval.
- **Login handoff first.** When the remote server is unknown or connection details are not already confirmed for this task, offer the [login profile example](templates/ssh-login.example.json) for the user to copy or fill at a path the user controls. The agent writes no real credential profile and does not fill a password, private key or passphrase through chat. Reply in the user's current language with the template path and a short explanation of fields, then pause to let the user finish the file and tell you its local path. Example (Chinese): «请将 [登录模板](templates/ssh-login.example.json) 另存为本机副本，填写 SSH 主机、账号和端口。使用密码时填 `password`；使用私钥时在 `key` 填本地私钥路径，`password` 留空。需要时填写 `key_passphrase` 或 `known_hosts`；密码与私钥二选一。将填写好的私人副本保存为受文件权限保护的 JSON，并把保存后的本地路径告诉我；不要将密码或私钥口令贴到聊天里。确认文件填写完毕后，我再读取并连接服务器。»
- **Read only the returned profile, not credentials elsewhere.** On the user's reply, read the named file and validate the connection fields in the helper. Reuse this connection within the task; do not search for other SSH files, local model installations or keys. For a new host without a confirmed key, ask the user to independently verify the fingerprint before any opt-in.
- **No local-model discovery.** Until a valid SSH connection and an explicit remote working root are obtained, do not use the agent host's cwd, open files, `find`, `ls`, glob or other search tools to locate GEOS-Chem source, buildings, data, reference runs or job configs. If remote login or a required user decision fails, report the specific step and ask; do not substitute local work or provision a new local copy.
- **Paths belong to the user.** After read-only checks allowed within the confirmed scope (for example `id`, `pwd`, `$HOME`, `df -h`), show what the server reports **without selecting it as the working root**. Ask the user to choose an absolute remote experiment root or reference run for this task; offer only an example per your user's language: «请确认这台服务器上用于本次 GEOS-Chem 的工作根目录或参考运行目录（绝对路径）。如果希望我用一个候选目录，可以先与您确认权限范围；在您确认之前我不会选定该目录，也不会在服务器上搜索源码或写入文件。» Do not infer consent from `$HOME`, a default directory or a plausible example. The same confirmation applies to any new working/run/build/output or reference path. Before using a write target, show the full path and what it is; obtain approval for that path. Candidate paths, relative directory names and an existing `CodeDir` link are not a substitute for approval of the intended location. **登录成功或只读查看不能代替路径选择。**

Build the append-only **local** record of original values, intended changes, operation source and explanations after reading baseline templates; do not put credentials, half-finished runtime configurations, full source copies or personal paths into the skill. A later adopted run may be recorded from the point it is actually observed: label the coverage and unknown history, never invent a baseline. The final log described below contains all parameters and actual corresponding source/rundir content, not only a summary.

## Hard constraints

1. **Privacy**: authenticate only via the method freshly confirmed by the user (for example a user-managed private login profile, password or SSH key where permitted). When the user chooses a profile, passwords and private-key material remain only in the user-managed profile, opened for this task and held transiently by the helper; never paste them into skills, run files, logs, prompts, examples or answers. Restrict the profile to the user's account, never commit or upload it. The helper reads JSON from stdin, not connection arguments; never borrow existing keys, configs or credential environment variables for this workflow. A fresh skill activation requires the login method and details to be confirmed again even for the same server; a follow-up within the already confirmed activation reuses that session without repeating secret prompts. Honor a requested other server by repeating the login and working-scope confirmation. Redact secrets before sharing evidence.
2. **Discover at runtime, ask for locations**: user inputs supply the login profile and all remote working/reference/target paths. Read-only server checks may verify those named locations and report bounded candidates for confirmation, but findings, a displayed `pwd`/`$HOME`, a typical path or lack of a suitable local workspace never select a remote path. Never reuse facts from an old transcript or the skill as site defaults. Ask for unresolved choices. Never fall back to searching the agent's or user's local files by default.
3. **Preserve existing assets**: read before writing. Create only the requested new run at a confirmed remote location. Never change the reference run, old source/build/output or a new directory/script that already exists without specific consent for that object. `CodeDir` may point to shared source affected by generated files: identify this and confirm isolation with the user if original code must stay unchanged. Authorized changes to a new run are not permission to overwrite a baseline.
4. **Stop on actual blockers**: missing login/data/required settings, ambiguous scientific choices, incompatible compilers/MPI, real job/build errors and destructive operations need evidence and a question. Missing Git for an explicitly untracked template is usually nonblocking if the directory and configuration are valid.
5. **Do not repeat side effects**: allow adequate tool time for compile/edit/submit. A timeout or dropped SSH connection may have completed an action; check the remote shell processes, files and scheduler before retrying. Submit **once**, especially after an unknown `sbatch` outcome.
6. **Report verified facts**: read back each phase. PENDING, RUNNING, directory creation or a few initial timestamps do not establish successful completion.
7. **Local log after success**: only after step 8 (Task checks) verifies that the requested run completed normally (COMPLETED, exit code `0:0`, no fatal error, verified artifacts) write the final log and evidence to the user's local workspace under phase 7. Say the run is still active/awaiting confirmation when it is not successful. Already collecting change evidence locally does not lift this gate. Archive only; do not modify/replay the completed run. Explicitly ask the user to confirm.
8. **Explicit approval for every new directory, on both sides**: every login re-confirmation selects an already existing, user-confirmed destination, or a new full path with explicit permission to create that directory. No implicit creation of a workspace, run, build, logs, temp, staging or other folder through commands, scripts, helpers, automatic temp files or bundled templates. If the intended task requires a folder the user did not authorize to create, stop before it is created and ask for that exact path. Merely giving a path for inspection is not permission to create it; inspect remotely only within the confirmed working scope. Read-only operations or in-memory processing that creates no directories are required before confirmation; do not bypass this by automatic scratch locations.

## Preparation details used within the ordered workflow (no separate execution phase)

The sections below provide reference procedures **within the numbered workflow step that uses them**. They do not require you to talk in that heading order: step 4 edits source, step 5 compiles, and step 6 configures parameters. Use step 3 to find the data/compiler/dependencies and create an authorized run only if the user explicitly reaches that setup work; defer source edits to step 4. For example, if an approved creation step must supply the run's first script/state before code can be modified, show the action and obtain that approved directory, keeping compile after source, parameters as the fitting step before job submission, and validation at the scheduled task-check step. Ask before any action to create or modify code/directories that is not yet authorized.

At **every fresh activation**, begin with the sequential questions in Remote-first initialization. Show only the first unresolved item (the first conversation step, login), wait for its answer, then move to the next. Do not send a combined request for server, workspace and directory permission. User may give details directly or choose the offered private login profile; never silently reuse a prior profile. An explicit prior-run pointer does not replace the current confirmation. Honor only fresh, explicit answers in this activation; don't repeat a confirmed item or later items a user already answered together. Remote credentials and working scope are mandatory inputs, not a fallback after examining local files.

| Item | Where it comes from |
|---|---|
| SSH host, port, user, authentication | Completed JSON profile returned by the user for this server. Ask for missing or invalid fields; never choose a key or retrieve credentials from elsewhere. Never display secrets. |
| Remote experiment root and new run path | User-confirmed absolute server path(s). For every new location, state the proposed full path and ask for approval; verify it is remote and the new target is absent. Do not derive remote location approval from the local profile path or `$HOME`. |
| Reference run | User-designated absolute remote path. At that location, read-only discovery can find candidate references and report their paths for explicit selection. This is not authorization to edit them. |
| Mechanism, meteorology, resolution, vertical levels | User; for “same settings”, read current reference `geoschem_config.yml`. |
| Start/end date, spin-up/analysis periods | User or explicit inheritance from reference. Verify date format and whether end is exclusive. |
| Initial conditions/restart | Named input, or the reference run's initial Restart. Check filename, internal time and required variables. |
| Diagnostic collections | User or reference `HISTORY.rc`. Inspect custom code for required diagnostic fields. |
| Periodic Restart output | **Ask and wait for a choice.** Recommend **every year** as default; offer a custom interval. Ignore old `End` as an answer only when the user explicitly selected it for this run. |
| Job name, partition/node, nodes/tasks/CPUs, time, memory/constraints | User; for an inherited job, inspect the reference **as currently configured** and scheduler. Physical requests, OMP/MPI threads and Slurm tasks are not interchangeable. |
| Compiler, NetCDF/HDF5, MPI/OpenMP | Actual reference `CMakeCache.txt`, loaded environment modules, compiler/library discovery and executable linkage; confirm usable paths. |

For “same as before”, verify from the live reference and record only differences requested now. This scientific-settings shortcut never authorizes automatic SSH reuse, a remote working root, a new folder or a local archive destination. Confirm scientific choices you cannot infer. **Regardless of prior settings, ask the user which periodic Restart interval to use for this new simulation**; do not infer it from a default `End`, a general diagnostic frequency or another experiment.

Before writing run settings/submitting, ask a numbered question in the **user's language**. For English, e.g.:

```text
How often should this simulation write Restart files? These are checkpoints for
future continuation, not the initial Restart input interval.
1. Once per year (recommended default)
2. Custom interval — give the number and unit (hours, days, months or years),
   and say whether it should be at 00:00 UTC.

You can reply directly, e.g. “yearly” or “every 6 hours”.
```

Use the same options in Chinese for Chinese users. Absence of an answer is not permission to select the default. If using an explicit value only for a separate, reversible preparation and deferring the final setting, keep it pending rather than claiming it was chosen. If the user explicitly chooses **no periodic Restart; write only at the end**, record that specific override and do not call it the yearly default.

## Login details and source/data discovery (steps 1–3)

### Login

Offer [the login example](templates/ssh-login.example.json) at initialization as described in remote-first initialization. The user owns the filled copy; keep blank optional fields unless needed, never assume a password/key from optional fields both being blank. The agent validates the profile and uses Python's `stdin` connection option, not a command argument, stdout or a network/chat upload for the profile. Example fields: `host` is your server DNS name or IP; `port` is SSH port (normally 22); `user` is your SSH account; use `password` **or** local private-key path in `key` (clear the other); optional `key_passphrase` protects that key and `known_hosts` supplies a trusted hosts file. Neither secret files nor filled profiles go in argv, a shell profile, Git or chat. Run the example below only after the user supplies the completed file path.

```bash
python <skill-dir>/scripts/ssh_exec.py --timeout 60 --stdin -- "pwd; id"
```

If tooling cannot inherit stdin, an orchestrator can open the returned file as a child-only stream, for example `with open(path, "rb") as profile_stream:` and `Popen([..., "--stdin", "--", "pwd; id"], stdin=profile_stream, stdout=PIPE, stderr=PIPE)`; read both pipes concurrently (such as via `Popen.communicate`) without logging their raw contents. This is an execution example, not an instruction to open a credential file before the user replies. The command runs on the intended remote server, **not on the agent's local shell**. The helper maintains one SSH connection for commands in one invocation; later helper calls reuse the validated local profile path for this task. The helper contains no connection defaults and never stores credentials; `--help` lists its options. `--stdin` must not be combined with environment-trust opt-ins. The lower-level `GC_SSH_*` interface is for an already-managed environment or explicit per-run opt-in after fingerprint confirmation, not the normal profile intake. Existing SSH/Paramiko clients are fine if the same profile handoff, privacy and trust checks apply. Do not borrow the user's existing SSH agent or `~/.ssh/config` for this workflow. Diagnose authentication/fingerprint/network failure separately from GEOS-Chem configuration.

After this activation's login method and working scope are confirmed, read-only identity/resource checks may run on the server (for example `df -h`), along with bounded inspection inside that confirmed scope (including `pwd`/`$HOME` there). These describe the connection; they do **not** confirm an experiment root or permission to create folders. Even if the user asked for login using an environment or session helper, that approval covers authentication only, not choosing or creating any path. The following inspection and `createRunDir.sh` commands are remote commands, not operations of the local login shell.

### Locate code, data, configs and scheduler

After the user confirms an absolute remote path, read-only inspection may search only that user-designated root/reference and its subdirectories (not a parent or sibling that was not approved, and never a local workspace or unrestricted `/`). Report a shortlist with exact remote paths and ask the user to select a candidate when the target is not already specified:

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

## Run-directory scaffold and source edit (steps 3–4, as authorized)

Before creating a directory, explicitly re-check that this fresh activation's user reply authorizes creation of this **exact proposed server-side absolute target**, not merely that they supplied the name or agreed to a parent. If it was not explicitly authorized, show the full path and ask; wait for confirmation. Do not substitute `$HOME`, a profile's directory, a previous chat location or a suggested path. Once confirmed, check the remote target does not exist. Only create that target remotely. If a proposed intermediate path, reference, build or generated output folder was not authorized for this activation, ask for that exact path before creation. A user who directs use only of existing folders means no new folders even if this workflow normally creates a run; pause with the missing location and ask.

When the user has reached the authorized directory setup, in the confirmed remote source directory run `createRunDir.sh` interactively, reading each displayed prompt. **Do not blindly replay menu numbers**: map the actual label to the mechanism, or record the user's confirmed template/source choices for the parameter step. The CLI's prompts for choosing the mechanism, grid, parent path or directory name are decisions; they don't grant permission to run later source edits or compilation. If this interactive step makes a new folder, only run it after the user's explicit creation permission for that exact path, and only for the already authorized setup. A PTY may be required; stop at unexpected prompts or nonzero status, do not recreate an existing directory. Confirm template validity, the input/output and `build`/`CodeDir` links, shared-source risks, and before-values before edits. Keep factual creation/template checks distinct from later requested scientific parameter customizations.

Source change itself belongs to **step 4**, not the initial find or the final parameter step. When the user authorizes that step, read the affected code and its context in the run's source copy; present proposed file(s), scope and reason. Never silently alter a reference/shared original. For an approved fix on the new copy, read the entire block, use a minimal precise patch/temp+atomic replacement/readback, and preserve evidence of original and final. Re-read files before further edits if they may have changed. If no source edit is needed don't invent one; show requested parameters remain for step 6. If code changes are proposed after a prior compile/submission, pause for authorization and record a separate change; do not assume permission to build or resubmit.

## Scientific configuration and emitted Restart settings (step 6)

Only configure at its ordered step from user decisions and verified template/data. Read relevant blocks completely, make minimal precise edits with readback (prefer a temporary file and atomic rename); re-read before changing again. Do not alter a reference/global toolkit to make the new run work. If an authorized change alters later behavior, record the new event rather than erasing previous values.

### Main settings and emissions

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

### Diagnostics (`HISTORY.rc`)

Check the appropriate active collections, e.g. Restart, SpeciesConc, MercuryEmis/DryDep/WetLossConv/WetLossLS as relevant. Validate `EXPID`, files/directories, sampling frequency, duration, mode and active collection flags. Include fields in the correct collection list, not other collections or comments. Preserve other diagnostics when changing Restart scheduling.

**Periodic Restart output (mandatory checkpoint).** Read the active collection named `Restart` and `.frequency`, `.duration`, `.mode`, `.fields`, `.filename`. The common template `'End'` for frequency and duration writes only at the simulation end: it does **not** mean yearly. Initial input reading happens in HEMCO and is separate from this output schedule. User's approved interval applies to both `.frequency` and `.duration` with the supported pairing; do not disable high-frequency Restart, change `instantaneous`, drop fields, or repurpose another diagnostic collection.

- For the **default yearly** option (if supported and the duration is sufficient), GEOS-Chem Classic commonly uses `00000100 000000` for each of `Restart.frequency` and `Restart.duration`; it is a **`YYYYMMDD hhmmss` style operator, not a literal date**. Monthly and daily operators differ (`00000100 000000` for month and `00000001 000000` for day in the documented convention). Verify from installed source before applying a nonstandard interval.
- **Custom** examples, only when supported/confirmed: every 6 hours `00000000 060000`, 7 days `00000007 000000`, 30 days `00000030 000000`, 2 years `00000200 000000`; do not guess natural-month/year operators (`00000600 000000` etc.) from the format alone. Inspect installed History utilities for time-string conversion, `DeltaYMD/DeltaHMS`, `FileWriteYmd/Hms`, `FileCloseYmd/Hms`, allowed equal/paired values, and whether an operator means months or years. Translate the user's chosen interval with that evidence; retain original values for audit. If the required period is ambiguous or unsupported, tell the user and ask for a feasible precise interval.
- Keep required punctuation/quotes consistent with the file, and don't edit only one of a paired frequency/duration. Check parsing log for the actual Frequency/Duration and `No diagnostic output will be created for collection: "Restart"`. An interval longer than the run cannot be advertised as producing a recurring checkpoint. For example, a 6-month run does not meet a “every 6 months” requirement (it needs at least that span to reach the first write); ask about accepting such an interval with a later first write or end-only output. Never choose for the user. Don't assume version 14.1.1 behavior is shared by every future release.
- Verify count/scheduling after crossing the first interval. The initial restart file already in the input directory is not a produced checkpoint; annual output is not monthly by default. Report the selected/effective period and actual observed files without mislabeling `'End'` as a bug when the user authorized it.

**Custom Hg diagnostics check.** Some custom `drydep_mod.F90` implementations unconditionally assign `State_Diag%DryDepVellu1`…`DryDepVellu20`. Their diagnostic buffers are allocated only when the HISTORY entries enable those diagnostics; missing entries can cause a `DEPVEL` SIGSEGV on null writes. For such code ensure the correct `DryDep.fields` contains all referenced cases. The previously encountered custom Hg suffix set is `DryDepVellu1_Hg0`…`DryDepVellu20_Hg0` (20 entries); confirm actual names/cases/allocation logic from the live source rather than extrapolating to another model. Keep missing custom diagnostics fix confined to the new run and record changes; don't suppress source writes or old run entries. After failure, report evidence and obtain authorization for edits/resubmission.

### Initial Restart input and time calibration

Read HEMCO restart filename/extension/flag, check matching files and source/experiment identity. Cold starts must have appropriate initial conditions; continuation/hot starts need the valid prior state. **Changing a filename does not change NetCDF time metadata.**

- Inspect `time:units`, calendar, values, dimensions and required variables. Typical time units are `minutes since <reference date> UTC`; `time` is absolute relative to that origin. Confirm the model's first simulated date/time matches the intended state.
- If the user supplied a restart for a different reference date, preserve original bytes; copy only into the new run before changing that authorized copy's time origin with `ncatted` or structured NetCDF writer. Example only after inspecting attributes:

```bash
ncatted -a units,time,m,c,"minutes since YYYY-MM-DD HH:MM:SS UTC" "$NEW_RESTART_COPY"
ncdump -h "$NEW_RESTART_COPY" | sed -n '/time:units/p'
```

- Record original/source hash and calibrated hash; compare variable arrays to the source to verify data unchanged except the intended time metadata, check size/permissions. Log before/after values and reason. Do not alter the original reference Restart or reuse calibrated BASE as a new calibration.
- A missing/dropped restart, mismatched time or wrong starting date calls for inspection of HEMCO path, HISTORY Restart filename template, start date and units, not blind resubmission.

## Compilation and installation (step 5)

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

## Slurm script preparation in the run directory (before step 7)

Use the requested job name/resources or the current verified reference settings, and live scheduler names. The optional [Slurm skeleton](templates/slurm.sh.tmpl) is parameterized; copy into the new run and fill values, do not overwrite an existing script. Direct launch example:

```bash
#SBATCH --job-name=<JOB_NAME>
#SBATCH --nodes=<NODES>
#SBATCH --ntasks-per-node=<TASKS_PER_NODE>
#SBATCH --partition=<PARTITION>
#SBATCH --chdir=<NEW_RUN_DIR>
#SBATCH --error=%j.err
#SBATCH --output=%j.out
#SBATCH --time=<HH:MM:SS>
#SBATCH --no-requeue
ulimit -s unlimited
time ./gcclassic > ./log
```

Omit/comment unsupported or unrequested memory/node pinning unless confirmed; never invent memory. Bind job cwd with `--chdir` or verified equivalent so inputs resolve from the new run. If reference runs `./gcclassic` directly, do not spontaneously add `mpirun`; add it only when build/site requires. Verify whether OMP threads must be explicit, actual CPU use, and Slurm task counts. Check syntax/read back directives and paths, appropriate file permissions, available partition/queue. No extra miscellaneous scripts needed when only running the model.

## Job submission and task checks (steps 7–8)

Only after authorization to submit, step 7 runs the single submission command below and records the job ID. Step 8 begins its checks when the user proceeds to task checking, or when they explicitly asked for submission and checking together in the same turn. Preserve the actual measured post-submission deadlines when switching turns: if the user returns within the timing window, read the actual scheduler/log/clock state, don't assume checks ran in the background or repeat `sbatch`. If the user returns later, verify the job/log current state and distinguish it from a first 5-second/30-second check. Report submission success separately from the subsequent task-health result. The following checks do not authorize another submission.

Record UTC time immediately after the successful `sbatch --parsable` response as the timing anchor `T0` **in the same operation**; do not count time spent composing a report as post-submit wait. For the English or Chinese request, task-check progress and the report use the user's language.

```bash
cd "$NEW_RUN_DIR"
sbatch --parsable slurm.sh
```

Capture the job ID (strip `;cluster` on `ID;cluster`). It is evidence of queued submission, not completion. If timeout leaves outcome uncertain, **do not submit again**: inspect scheduler/processes/current user's queue and job files; reuse a confirmed ID or report what is uncertain. Determine actual scheduling start separately (for example Slurm `Start` UTC); wall-clock time since submission can include queue wait.

**Stage 1: fast check at 5 seconds after `T0`.** Wait `max(0, (T0 + 5 seconds) - current UTC)` only if that time is still in the future. This stage is an **error check**, not a long running-health assessment at 30 seconds. Generate the active run paths from the job's verified working directory (the submitted `--chdir` when confirmed); do not read a different run's `log` or `.err`.

Check the job's recorded exit info (`sacct -X`), queue entry if it is still present (`squeue`, with a state column that distinguishes an absent entry from a reported state), the verified Slurm stdout/stderr paths (`.out`/`.err` may be configured differently), and the simulator main log if it exists. Check the configured and mapped actual paths, not only default names. Read log contents as text; `grep -a` on an arbitrary log file could print binary noise. Logs may not be flushed at 5 seconds. Scheduler failures, missing executable/input, permission errors, restarts/rejections/requeue, nonzero/abnormal job exits, and clear Fortran/runtime fatal markers are problems to report now. Empty stderr immediately after submission or a pending job is **not** proof of success, but also not an error.

- **Confirmed error or job already terminated unsuccessfully:** immediately stop the monitoring sequence and report the problem to the user in plain language: exact job ID/state/exit code or signal, error excerpt, first affected stage and evidence source. If the cause is not proven, state the likely cause and what evidence is still needed. Do not wait another 30 seconds to report a known error, and do not edit/resubmit it. For a just-started failure, handle it like a failed job in the final report.
- **No confirmed error by the 5-second check:** do not early-claim that the job runs correctly or poll repeatedly. Proceed to Stage 2. **PENDING** at 5 seconds is not a runtime error; report queue state/reason and whether an ETA is possible, but still do scheduled monitoring only where it can expose an error. A pending job has no reliable runtime ETA derived from observed progress; if the site has historical start-time predictions, you may label an estimate and its uncertainty based on live queue/priorities, or say it cannot be reliably predicted.

**Stage 2: not earlier than 30 seconds after `T0`.** After a clean fast check, wait until at least the 30-second deadline (normally `max(0, T0 + 30 s - current UTC)`, because Stage 1 already consumed most of that period). If a scheduled status check fails because of a transient error or a lost connection, retry only the read-only check as needed, checking the existing scheduler ID/job files rather than submitting again. At this later point examine **runtime problems**: job state/exit, current stderr/fatal or runtime message, actual startup/loading failure, progress in simulator UTC date and time, stalls/errors, output/write failures, missing restart/input and resource failures. A job that completed during the interval must be verified on completion rather than assumed healthy. Report new problems as soon as they are confirmed; don't pollute the check with unrelated historical failures.

Example checks: redact secrets before including any error excerpt; actual stdout may be in configured path rather than the defaults below.

```bash
date -u +%s
squeue -h -j "$ID" -o '%i|%u|%j|%P|%T|%M|%D|%C|%R|%S|%E'
sacct -X -j "$ID" -n -o JobID,JobName,Partition,State,ExitCode,Elapsed,Start,End,NodeList
cd "$VERIFIED_JOB_WORKDIR"
ls -l --time-style=long-iso <ACTUAL_SLURM_STDOUT> <ACTUAL_SLURM_STDERR> <ACTUAL_MODEL_LOG>
wc -c <ACTUAL_SLURM_STDERR> <ACTUAL_SLURM_STDOUT>
tail -n 25 <ACTUAL_SLURM_STDERR>
tail -n 25 <ACTUAL_MODEL_LOG>
grep -a -- '---> DATE:' <ACTUAL_MODEL_LOG> | tail -n 3
```

Use sufficient tool timeout or separate calls for the fast/later stages; don't lose already scheduled timing or get blocked for 30 seconds when a clear failure is already observed. The wait is not proof the process stopped. If SSH dropped, it may still run: inspect first, never replay submission. Intermediate reporting language must be honest: at 5 seconds no detected errors means only the quick check passed; at 30 seconds RUNNING means it has begun progressing, not finished successfully. Delay local modification-log generation until verified normal completion (task-check step, then the post-success archive procedure below).

Interpret literally in `squeue`/`sacct`:

- **PENDING** — not running yet; explain reason/constraints, don't say completed or silently change resources/resubmit.
- **RUNNING** — report allocation and current simulated time; verify no fatal errors, confirm progress across timing observations. Compute an ETA and tell user when both run start and progress evidence are available (below); otherwise report what is unknown. The local successful-run log remains pending.
- **COMPLETED** — verify scheduler state/exit `0:0`, no fatal stderr/runtime error, normal model ending and requested artifacts before calling success. Buffered stdout or an output not yet due is not automatically a crash; check requested frequency/time. Once attained, evaluate normal completion here in step 8, report the actual finish time (not an ETA), then proceed to the post-success local log procedure with authorized destination and creation.
- **FAILED/CANCELLED/TIMEOUT or nonzero exit** (may appear as `46:0` or `11:0`) — read `sacct`, `.err`/runtime stderr traceback (`SIGSEGV`, `forrtl` etc.), main log flags (`FATAL`, `error termination`) and last timestamps. Report evidence and options immediately; default no automatic edit or resubmission. Prior failure evidence must remain; authorized repair gets separate change/try records and new job ID.

**Estimate finish time only from observed progress, in the user's language.** “RUNNING” alone is insufficient. First tally/confirm remaining simulated time `R` from the start, configured exclusive end and actual last-completed simulated timestamp in the startup/runtime log. Be explicit about incomplete heartbeat intervals and planner wording; do not turn requested/config total into actual completed time. Use at least **two distinct simulated timestamps with distinct measured UTC observation times**, in a stable progress-producing stage; the short first check often has insufficient progress, so don't fabricate an ETA from scheduler “RUNNING” status. If two observations are not available yet, report that the ETA is currently unavailable and check at the next natural progress checkpoint. When the requested submission check is the 5-second and 30-second pair, the exact ETA can instead be given with the 30-second report (if dates advanced) or after another scheduled observation, not by delaying the required status report to accumulate timing data. Define removed startup overhead carefully by the observation anchor (e.g. progress advancing `d` simulated seconds per stable measured `dt` elapsed seconds between two UTC observations). Do not divide by CPU time/scheduler elapsed if measuring from an earlier job start with unmet startup overhead.

```text
Observed throughput = Δ simulated time / Δ observed wall time  (same units)
Remaining time ≈ R / observed throughput
Estimated finish (UTC) ≈ final observation UTC + measured overhead + R / observed throughput
```

Exclude queue wait and non-running gaps from the throughput interval; if job starts later, use its actual scheduling start and last completed date/time to expose startup overhead. For a running job, retained startup overhead up to the first progress observation already consumed part of total wall time: estimating from its last progress point adds remaining work; estimating from scheduling start includes a measured or reasonably bounded allowance for initialization/IO. Add any known, evidence-based systematic paused periods separately and do not blindly subtract a similar benchmark's speed as if it were this job. If only submission time is known and no separated queue start, don't give false precision. PENDING/inactive jobs may have resource/hold time; show its queue status rather than inventing a stable runtime. Save numeric source timestamps, measured elapsed, progress numerator/denominator and calculation basis for the final report.

Report the ETA as a **UTC timestamp plus user's local timezone where practical** (or the explicit UTC instant and unambiguous relative estimate), with a range when startup, heterogeneous load, a long pause, output bursts or few samples make it uncertain. State it is an estimate with observed speed, not a promised completion time. Very short samples have wider uncertainty, a stall or stalled progress invalidates extrapolation, and a clear error cancels/revises it. If the run is already complete use actual time; if PENDING unable to estimate clearly say why and next check. Do not fabricate minutes/seconds or silently assume nominal throughput from another experiment.

## Post-success local modification log and confirmation (follows verified step 8)

### 7.1 Timing and local destination

Write the final run log and evidence only after the requested run passes the success checks above. Never resubmit or continue the simulation just to create/collect this log. An ongoing or failed run is not “successfully archived with the final record”. On a language-neutral successful retrieval, communications still use the user's language.

**Local** here has one narrow meaning: the final, post-success evidence archive on the user's machine that initiated this task. It is not execution of GEOS-Chem and is not selected by searching that machine for model files. Before writing the archive, show the proposed archive path and ask the user to confirm its destination and whether a new directory may be created; no search-placeholder workspace path is chosen automatically. Use the authorized destination without overwriting, create only the agreed new package, and redact any credential references. Never include passwords, private keys, profiles, auth-cache environments, `.ssh` or personal keys. Preserve scientific/numerical/runtime parameters (including actual remote paths as evidence). Missing Git does not waive this archive.

### 7.2 Complete parameter and change records

Suggested package, names may vary, required meaning may not:

```text
modification-log.md              human-readable timeline, decisions, tables, limits
parameters.tsv                   effective/default/discovered/revised values
parameter-changes.diff           accurate baseline text patch where applicable
changes.tsv                      append-only UID, UTC time, scope, lines, hash, cause
artifacts-manifest.tsv           logical origin, archived relative path, hashes
evidence-original/               applicable baseline config/source/attribute content
evidence-final/                  complete final corresponding content
checksums.sha256                 local archive integrity
```

Write the human-readable log in **the user's current language** (not hardcoded Chinese); keep parsed keys and code excerpts verbatim. Include job ID and completion evidence, chronological operations and authorizations, for each real modification old→new content and rationale, final parameters, hashes and evidence links, coverage and any unknowns.

`parameters.tsv` with tabs, at minimum `parameter`, `scope`, `source_or_value`, `final_value`, `basis`, `status`; cover:

- mechanism/met/grid/resolution/vertical levels/dates/data root/emissions and HEMCO read switches;
- initial Restart input + copies, calibrated metadata before/after, time coordinate, variables/dims, values unchanged validation;
- explicit periodic Restart settings `.frequency`/`.duration`, original `'End'` or operator, interpretation, user's decision; distinguish from input restart;
- enabled diagnostics, DryDep additions/count/name, sampling/output paths/duration/mode and EXPID;
- actual compiler/toolchain and library prefixes, build macros/flags, installed executable and attributes; allocation, job name/partition/node/tasks/CPUs/threads/walltime/workdir, actual launcher, log/error destinations and runtime status;
- actual default/inherited, requested, observed and revised values, never conflating default with effective. Read back startup settings and cite where configured elsewhere (environment/version) rather than guessing. Credential-free scientific and configuration evidence stays intact.

`changes.tsv` and the timeline identify only observed edits, their scope (source/rundir/nested build config/scheduler/input data attributes), file, line/symbol, before/after, actor authorization, result and evidence reference. Reconstructing evidence is not “another edit”. Where nothing in source changed, say zero content edits and keep snapshot/hash; don't manufacture an edit or a throwaway patch. Baseline template may be custom upstream source: distinguish inherited content from changes during this task. For binary `ncatted` time attribute changes, log NetCDF attribute/time readback and data equality; literal textual diff may not apply. Preserve intermediate edits as append-only events; final copy handles effective state, the log traces changes. Never assert an unverified original baseline or claim that another run's altered setting was inherited.

### 7.3 Source and run-directory content: final, baseline and provenance

After successful run verified and target chosen, **read-only** collect what the model actually used. Start from installed run `CodeDir` (resolve symlink, actual target and version/commit; identify whether shared), and actual `cwd`/rundir mapping. Use earlier read-only baseline snapshots + source code control/imported archive where available. Do not freeze by editing linked shared code after the run, warming caches or rerunning; pin baseline before execution and note actual referenced readiness. Copying via SFTP to local does not modify the run.

`artifacts-manifest.tsv` must map for each retained item: type (source/rundir/build-config/scheduler), original location, local relative path, symlink→target if any, inclusion rationale, content-change marker, bytes, SHA-256, timestamp/baseline reference and job ID. `checksums.sha256` verifies local files against final source bytes/calculated hashes (local-only verification does not require re-reading every file remotely if the same archive was read). Distinguish complete file content from metadata-only entries.

1. **GEOS-Chem source**: inspect and archive actual participating `CodeDir` code such as `Interfaces/GCClassic`, `GeosCore`, `HCM`/HCO interface, `History`, `GeosUtil`, `KPP` (as used by this mechanism), modified files plus relevant build/interface code in full before/after where available. **Do not archive only a diff**: every actual edit is contextualized by full original/final files. Unchanged model source entries carry file paths and baseline hashes; where full reviewable proof is required fetch unmodified effective source according to a list and explicitly exclude `.git`, object files, big binaries or unrelated docs so coverage is honest. Do not mistake this generic skill or a similar old source tree for the code actually used in the experiment. Build-time generated .F90/interface writes are source-generated/build-config entries where relevant.
2. **rundir/config**: archive complete effective content of `geoschem_config.yml`, `HISTORY.rc`, `HEMCO_Config.rc`, used custom settings/parameter inputs, run/slurm scripts, environment/compiler settings if applied and actual entry-point targets. Preserve full text, not only selected values. For initial Restart NetCDF, record complete relevant `ncdump` attribute original/final, time/axis verification and hashes/sizes, avoiding a huge redundant binary unless user explicitly asks within their storage budget. Binary/data outputs generally not uploaded; they are evidence of run outcome as needed. Keep all configuration parameters, no credential secrets.
3. **nested/generated build details**: record CMake/make-generated configuration, generated KPP/interface source actually changed over baseline, or define selective exclusions. Record bulk compiled object/library counts, paths, versions, directory/hash summaries and selection rules where individual text copies are inappropriate. Effective compiled code is identified by build image/cache/reference hash. Make coverage limits explicit rather than claiming “full source/binary backup”.
4. **Baseline/proof**: an available observed pre-edit file is the original; validated base version/archived template can supply upstream baseline when actually applicable. Never infer an old file's bytes from final content. If original is unavailable report a known gap and supply available line diff/context. Compare with a reference only as evidence, not automatic proof that the current session changed all differences.

### 7.4 Local write, validation, and explicit confirmation

Use SFTP or similar **read-only on source** when the local tool cannot read remote files; do not create a writable remote replica simply to stage logs. Do not chmod/chown the run or touch files for read permission. If read permission blocks an item, name the gap rather than bypassing. Do not re-upload to the finished run.

Obtain the required new-location permission for a fresh activation before creating **any** local output folder, including the post-success archive or its intermediates. If the user hasn't approved a local destination, finish read-only checks and ask for a destination/new-folder permission; do not create a missing directory as default. Persist UTF-8 in the user-approved paths; read back markdown/TSV and verify hashes. Windows legacy encoding can corrupt user-language logs. Check every change has corresponding evidence; original/final content opens and matches the manifest; no secrets; summarize omitted bulk files/extraction scope and any missing baseline. In the user's language, provide local log link, outcome, final key settings and limits (including no source changes if true), then ask them to inspect and **confirm** the parameters and edits.

For English request, use e.g.:

> The simulation finished successfully. I saved the source, rundir files, effective parameters and modification evidence to the local change log: [change log](<log-link>). Please inspect it and confirm whether the modifications and final parameters match what you intended. If anything differs, tell me what to correct; I have not changed or rerun the completed simulation.

For Chinese requests, use the equivalent clear Chinese confirmation sentence, linking the local log. If the simulation is not yet verified complete or local archival is incomplete, say what exists (including earliest retained evidence) and what is pending; never ask for “successful log confirmation” when no successful log was delivered. A file link is not the user's confirmation; wait for their response before treating it as approved, and take direction before reverting or resubmitting.

### 7.5 Concise final report

Include new run path as this run's actual fact (never put it in generic skill templates), mechanism/met/grid/levels/dates, initial Restart provenance/time calibration, **selected and actually applied periodic Restart interval**, relevant diagnosis edits and CMake result; jobname/ID, allocation and requested vs observed status, last timestamp/output and time. For a queued, failed or running job, explicitly give the 5-second quick-check result if available (confirmation only, with no detected error means it passed that check only), then the 30-second runtime check status or why it wasn't reached (e.g. confirmed error ended monitoring). For a started job without completion evidence, give observed progress and the measured ETA (timestamp with timezone and estimate range), or explain the measurement is unavailable if RUNNING alone. Use actual completion time after success, not an invented ETA. While still RUNNING, explicitly state what remains to check. After success include local log link, validation/coverage and confirmation request in the user's language. Keep secrets out of all artifacts and messages.

See the [login profile example](templates/ssh-login.example.json), [troubleshooting reference](references/troubleshooting.md), and optional [Slurm skeleton](templates/slurm.sh.tmpl). The login example is a local handoff form, not a file to upload to the server or repository.
