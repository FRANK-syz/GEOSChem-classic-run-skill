#!/usr/bin/env python3
"""Local, non-secret memory for GEOS-Chem Classic runs.

Stores only the last successfully verified SSH server identity, a reference to
the user's private login profile (never its contents), the last verified remote
workspace, and optional non-secret environment hints for that same server.
The default location is:

    ${DSH_HOME:-~/.dsh}/state/geoschem-classic-run-memory.json

Examples:
    python run_memory.py show
    python run_memory.py profile-identity --profile /path/to/private-login.json
    python run_memory.py update-login --host HPC_HOST --port 22 --user USER \
        --profile /path/to/private-login.json --remote-pwd /home/USER
    python run_memory.py update-workspace --path /path/on/server/workspace
    python run_memory.py update-environment \
        --source-root /path/on/server/GCClassic-14.1.1 \
        --source-version 14.1.1 --data-root /path/on/server/GEOS-Chem-data \
        --create-run-dir-script /path/on/server/GCClassic-14.1.1/run/GCClassic/createRunDir.sh \
        --toolchain "gfortran + OpenMPI" --modules gcc,openmpi,netcdf-fortran \
        --partition compute --account myproject
    python run_memory.py clear-workspace
    python run_memory.py clear

The helper never stores login profile contents.  It stores only the profile's
local path.  The optional profile-identity subcommand reads that private
profile solely to return host/port/user for a consistency check, and never
prints passwords, keys, passphrases or other secret fields.  Credentials
belong in that private profile.  The memory file must not be placed in the
skill repository, GitHub, or a run log.
"""

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


SCHEMA_VERSION = 2
SUPPORTED_SCHEMA_VERSIONS = {1, 2}
MEMORY_KIND = "geoschem-classic-run-memory"
MEMORY_NAME = "geoschem-classic-run-memory.json"


class MemoryError(Exception):
    """A memory file or input cannot be used safely."""


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def memory_path(cli_value=None):
    if cli_value:
        return Path(cli_value).expanduser()
    override = os.environ.get("GEOSCHEM_RUN_MEMORY_FILE", "").strip()
    if override:
        return Path(override).expanduser()
    dsh_home = os.environ.get("DSH_HOME", "").strip()
    root = Path(dsh_home).expanduser() if dsh_home else Path.home() / ".dsh"
    return root / "state" / MEMORY_NAME


def clean_single_line(value, label, allow_empty=False):
    if not isinstance(value, str):
        raise MemoryError(label + " must be a string")
    value = value.strip()
    if not value and not allow_empty:
        raise MemoryError(label + " cannot be empty")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in value):
        raise MemoryError(label + " cannot contain control characters or line breaks")
    return value


def clean_port(value):
    if isinstance(value, bool):
        raise MemoryError("port must be an integer from 1 to 65535")
    try:
        port = int(value)
    except (TypeError, ValueError):
        raise MemoryError("port must be an integer from 1 to 65535")
    if not 1 <= port <= 65535:
        raise MemoryError("port must be an integer from 1 to 65535")
    return port


def clean_local_path(value):
    value = clean_single_line(value, "profile path", allow_empty=True)
    if not value:
        return None
    path = Path(value).expanduser()
    if not path.is_file():
        raise MemoryError("login profile does not exist as a local file: " + value)
    return str(path.resolve())


def clean_remote_path(value):
    value = clean_single_line(value, "remote path")
    if not value.startswith("/"):
        raise MemoryError("remote path must be an absolute POSIX path beginning with /")
    return value


def read_profile_identity(value):
    """Read only host/port/user from a private profile and never echo secrets."""
    value = clean_single_line(value, "profile path")
    path = Path(value).expanduser()
    if not path.is_file():
        raise MemoryError("login profile does not exist as a local file: " + value)
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise MemoryError("cannot read login profile: " + type(exc).__name__)
    if len(data) > 131072:
        raise MemoryError("login profile exceeds 128 KiB")
    try:
        profile = json.loads(data.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        raise MemoryError("login profile is not valid UTF-8 JSON")
    if not isinstance(profile, dict):
        raise MemoryError("login profile must be a JSON object")
    host = clean_single_line(profile.get("host"), "profile host")
    user = clean_single_line(profile.get("user"), "profile user")
    if any(ch.isspace() for ch in host) or any(ch.isspace() for ch in user):
        raise MemoryError("profile host and user cannot contain whitespace")
    port = clean_port(profile.get("port", 22))
    return {"host": host, "port": port, "user": user}


def empty_memory():
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": MEMORY_KIND,
        "updated_at_utc": None,
        "server": None,
        "workspace": None,
        "environment": None,
    }


def validate_server(server):
    if server is None:
        return None
    if not isinstance(server, dict):
        raise MemoryError("memory 'server' must be an object or null")
    for key in ("host", "user", "last_remote_pwd"):
        clean_single_line(server.get(key), "server." + key)
    clean_port(server.get("port"))
    if server.get("login_method") not in ("profile", "other"):
        raise MemoryError("server.login_method must be 'profile' or 'other'")
    profile = server.get("login_profile_path")
    if profile is not None:
        clean_single_line(profile, "server.login_profile_path")
    if server.get("login_method") == "profile" and not profile:
        raise MemoryError("profile login memory needs server.login_profile_path")
    if server.get("last_login_status") != "connected":
        raise MemoryError("server.last_login_status must be 'connected'")
    clean_single_line(server.get("last_verified_at_utc"), "server.last_verified_at_utc")
    return server


def validate_workspace(workspace):
    if workspace is None:
        return None
    if not isinstance(workspace, dict):
        raise MemoryError("memory 'workspace' must be an object or null")
    clean_remote_path(workspace.get("path"))
    if workspace.get("status") != "verified":
        raise MemoryError("workspace.status must be 'verified'")
    clean_single_line(workspace.get("verified_at_utc"), "workspace.verified_at_utc")
    return workspace


def validate_environment(environment):
    if environment is None:
        return None
    if not isinstance(environment, dict):
        raise MemoryError("memory 'environment' must be an object or null")
    allowed = {
        "source_root",
        "source_version",
        "data_root",
        "create_run_dir_script",
        "reference_run_dir",
        "toolchain",
        "modules",
        "scheduler_partition",
        "scheduler_account",
        "verified_at_utc",
    }
    if set(environment) - allowed:
        raise MemoryError("environment memory has unsupported fields")
    for key in ("source_root", "data_root", "create_run_dir_script", "reference_run_dir"):
        value = environment.get(key)
        if value is not None:
            clean_remote_path(value)
    for key in ("source_version", "toolchain", "scheduler_partition", "scheduler_account"):
        value = environment.get(key)
        if value is not None:
            clean_single_line(value, "environment." + key)
    modules = environment.get("modules")
    if modules is not None:
        if not isinstance(modules, list) or any(not isinstance(item, str) for item in modules):
            raise MemoryError("environment.modules must be a list of strings or null")
        for item in modules:
            clean_single_line(item, "environment.modules")
    clean_single_line(environment.get("verified_at_utc"), "environment.verified_at_utc")
    facts = [key for key in allowed - {"verified_at_utc"} if environment.get(key) is not None]
    if not facts:
        raise MemoryError("environment memory must contain at least one verified fact")
    return environment


def load_memory(path):
    if path.is_symlink():
        raise MemoryError("memory path cannot be a symbolic link: " + str(path))
    if not path.exists():
        return None
    if not path.is_file():
        raise MemoryError("memory path is not a regular file: " + str(path))
    try:
        with path.open("r", encoding="utf-8") as handle:
            memory = json.load(handle)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise MemoryError("cannot read local memory: " + type(exc).__name__)
    if not isinstance(memory, dict):
        raise MemoryError("local memory must be a JSON object")
    version = memory.get("schema_version")
    if version not in SUPPORTED_SCHEMA_VERSIONS or memory.get("kind") != MEMORY_KIND:
        raise MemoryError("unsupported or invalid local memory schema")
    if version == 1:
        memory.setdefault("environment", None)
        memory["schema_version"] = SCHEMA_VERSION
    validate_server(memory.get("server"))
    validate_workspace(memory.get("workspace"))
    validate_environment(memory.get("environment"))
    clean_single_line(memory.get("updated_at_utc"), "updated_at_utc", allow_empty=True)
    return memory


def save_memory(path, memory):
    memory = dict(memory)
    memory["schema_version"] = SCHEMA_VERSION
    memory["kind"] = MEMORY_KIND
    memory["updated_at_utc"] = utc_now()
    validate_server(memory.get("server"))
    validate_workspace(memory.get("workspace"))
    validate_environment(memory.get("environment"))
    if path.exists() and (path.is_symlink() or not path.is_file()):
        raise MemoryError("refusing to replace a non-regular or symbolic-link memory path")
    parent = path.parent
    parent_created = not parent.exists()
    parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if parent_created:
        try:
            os.chmod(parent, 0o700)
        except OSError:
            pass
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            prefix=path.name + ".",
            suffix=".tmp",
            dir=str(parent),
            delete=False,
        ) as handle:
            temp_name = handle.name
            json.dump(memory, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.chmod(temp_name, 0o600)
        except OSError:
            pass
        os.replace(temp_name, path)
        temp_name = None
    finally:
        if temp_name:
            try:
                os.unlink(temp_name)
            except OSError:
                pass
    return memory


def reusable(memory):
    server = (memory or {}).get("server")
    workspace = (memory or {}).get("workspace")
    environment = (memory or {}).get("environment")
    return {
        "login": bool(
            server
            and server.get("last_login_status") == "connected"
            and server.get("login_method") == "profile"
            and server.get("login_profile_path")
        ),
        "workspace": bool(
            server
            and workspace
            and workspace.get("status") == "verified"
        ),
        "environment": bool(server and environment and environment.get("verified_at_utc")),
    }


def emit(payload):
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--memory-file", help="Explicit memory file override for tests or a user-chosen location.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("show", help="Show local memory and whether login/workspace/environment reuse is possible.")

    profile_info = commands.add_parser(
        "profile-identity",
        help="Read only host/port/user from a private login profile; never prints secrets.",
    )
    profile_info.add_argument("--profile", required=True)

    update_login = commands.add_parser("update-login", help="Record a successful, freshly verified SSH login.")
    update_login.add_argument("--host", required=True)
    update_login.add_argument("--port", type=int, default=22)
    update_login.add_argument("--user", required=True)
    update_login.add_argument("--profile", help="Local path to the private login JSON; contents are never read.")
    update_login.add_argument("--remote-pwd", required=True, help="Remote pwd result from the fresh connection.")

    update_workspace = commands.add_parser("update-workspace", help="Record a remote-verified workspace.")
    update_workspace.add_argument("--path", required=True, help="Canonical absolute remote workspace path.")

    update_environment = commands.add_parser(
        "update-environment",
        help="Record optional, non-secret, remote-verified environment hints for faster discovery.",
    )
    update_environment.add_argument("--source-root")
    update_environment.add_argument("--source-version")
    update_environment.add_argument("--data-root")
    update_environment.add_argument("--create-run-dir-script")
    update_environment.add_argument("--reference-run-dir")
    update_environment.add_argument("--toolchain")
    update_environment.add_argument("--modules", help="Comma-separated loaded module names.")
    update_environment.add_argument("--partition")
    update_environment.add_argument("--account")

    commands.add_parser("clear-workspace", help="Forget a remembered workspace that failed remote verification.")
    commands.add_parser("clear", help="Remove local memory only when the user explicitly asks to forget it.")

    args = parser.parse_args()
    path = memory_path(args.memory_file)
    try:
        if args.command == "show":
            memory = load_memory(path)
            emit({
                "ok": True,
                "memory_file": str(path),
                "exists": memory is not None,
                "reusable": reusable(memory),
                "memory": memory,
            })
            return 0

        if args.command == "clear":
            if path.is_symlink() or (path.exists() and not path.is_file()):
                raise MemoryError("refusing to remove a non-regular or symbolic-link memory path")
            existed = path.exists()
            if existed:
                path.unlink()
            emit({"ok": True, "memory_file": str(path), "removed": existed})
            return 0

        if args.command == "profile-identity":
            emit({"ok": True, "identity": read_profile_identity(args.profile)})
            return 0

        memory = load_memory(path) or empty_memory()
        if args.command == "update-login":
            host = clean_single_line(args.host, "host")
            user = clean_single_line(args.user, "user")
            if any(ch.isspace() for ch in host) or any(ch.isspace() for ch in user):
                raise MemoryError("host and user cannot contain whitespace")
            port = clean_port(args.port)
            remote_pwd = clean_remote_path(args.remote_pwd)
            profile = clean_local_path(args.profile)
            previous = memory.get("server")
            same_server = bool(
                previous
                and previous.get("host") == host
                and previous.get("port") == port
                and previous.get("user") == user
            )
            now = utc_now()
            memory["server"] = {
                "host": host,
                "port": port,
                "user": user,
                "login_method": "profile" if profile else "other",
                "login_profile_path": profile,
                "last_login_status": "connected",
                "last_verified_at_utc": now,
                "last_remote_pwd": remote_pwd,
            }
            if not same_server:
                memory["workspace"] = None
                memory["environment"] = None
            action = "update-login"
        elif args.command == "update-workspace":
            if not memory.get("server"):
                raise MemoryError("cannot save a workspace before a successful login is recorded")
            workspace_path = clean_remote_path(args.path)
            memory["workspace"] = {
                "path": workspace_path,
                "status": "verified",
                "verified_at_utc": utc_now(),
            }
            action = "update-workspace"
        elif args.command == "update-environment":
            if not memory.get("server"):
                raise MemoryError("cannot save environment memory before a successful login is recorded")
            updates = {}
            for key, value in (
                ("source_root", args.source_root),
                ("data_root", args.data_root),
                ("create_run_dir_script", args.create_run_dir_script),
                ("reference_run_dir", args.reference_run_dir),
            ):
                if value is not None:
                    updates[key] = clean_remote_path(value)
            for key, value in (
                ("source_version", args.source_version),
                ("toolchain", args.toolchain),
                ("scheduler_partition", args.partition),
                ("scheduler_account", args.account),
            ):
                if value is not None:
                    updates[key] = clean_single_line(value, key)
            if args.modules is not None:
                modules = [item.strip() for item in args.modules.split(",") if item.strip()]
                if not modules:
                    raise MemoryError("--modules requires at least one module name")
                for item in modules:
                    clean_single_line(item, "module")
                updates["modules"] = modules
            if not updates:
                raise MemoryError("update-environment needs at least one environment option")
            environment = dict(memory.get("environment") or {})
            environment.update(updates)
            environment["verified_at_utc"] = utc_now()
            memory["environment"] = environment
            validate_environment(memory["environment"])
            action = "update-environment"
        elif args.command == "clear-workspace":
            if not memory.get("workspace"):
                raise MemoryError("local memory has no remembered workspace to clear")
            memory["workspace"] = None
            action = "clear-workspace"
        else:
            raise MemoryError("unknown command")

        saved = save_memory(path, memory)
        emit({
            "ok": True,
            "memory_file": str(path),
            "action": action,
            "reusable": reusable(saved),
            "memory": saved,
        })
        return 0
    except MemoryError as exc:
        print("run_memory error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
