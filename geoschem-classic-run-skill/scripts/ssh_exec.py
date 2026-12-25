#!/usr/bin/env python3
"""Minimal SSH helper for the geoschem-classic-run-skill.

Requires paramiko. For a new task, the --stdin option reads one JSON profile
from the user's completed copy of templates/ssh-login.example.json. It has no
built-in server defaults, and this script never writes the profile or logs it:

  {"host": "<REMOTE_HOST>", "port": 22, "user": "<SSH_USERNAME>",
   "password": "<PASSWORD>", "key": "", "key_passphrase": "",
   "known_hosts": ""}

Port defaults to 22 when omitted; password and key are mutually exclusive and
one is required (empty values are not credentials). key/known_hosts accept
local paths. A private key's passphrase may also be provided through a
per-task getpass prompt; never put secrets in command arguments or logs.

The --stdin flow refuses unknown host keys. After independently confirming a
fingerprint, an operator can use the lower-level environment interface:
GC_SSH_HOST, GC_SSH_USER, optional GC_SSH_PORT, GC_SSH_PASSWORD or GC_SSH_KEY,
optional GC_SSH_KEY_PASSPHRASE, GC_SSH_KNOWN_HOSTS, and (only after confirmation)
GC_SSH_TRUST_NEW_HOST=1. Those variables remain supported for existing callers.

Examples (placeholders, not real credentials; put the profile on stdin):
  python ssh_exec.py --timeout 60 --stdin -- "pwd; id"
  python ssh_exec.py --timeout 300 --command-file probe.sh
  python ssh_exec.py --upload local_file /confirmed/remote/path

The helper does not decide whether a remote write is authorized. Review that
before calling it. A timeout/connection drop can leave a remote command
running; inspect state before retrying any mutating action.
"""

import argparse
import getpass
import json
import os
import posixpath
import sys
import uuid
from pathlib import Path


def _require_paramiko():
    try:
        import paramiko
    except ImportError:
        raise SystemExit("Paramiko is required: install it for this Python interpreter.")
    return paramiko


def _truthy(value):
    return str(value or "").strip().lower() in {"1", "true", "yes", "on"}


_PROFILE_FIELDS = {"host", "port", "user", "password", "key", "key_passphrase", "known_hosts"}


def _read_profile(stream):
    """Read a small, strict JSON handoff from stdin without echoing its contents."""
    data = stream.read(131073)
    if len(data) > 131072:
        raise SystemExit("SSH login profile exceeds 128 KiB.")
    if not data.strip():
        raise SystemExit("Expected a completed SSH login JSON profile on stdin; no connection attempted.")
    try:
        profile = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise SystemExit("SSH login profile must be UTF-8 JSON without a byte-order mark or a NUL terminator; no connection attempted.")
    if not isinstance(profile, dict) or not set(profile).issubset(_PROFILE_FIELDS):
        raise SystemExit("SSH login profile must be an object with only the documented fields.")
    for name in _PROFILE_FIELDS - {"port"}:
        if name in profile and not isinstance(profile[name], str):
            raise SystemExit("SSH login profile field must be a string: " + name)
    for name in ("host", "user"):
        value = profile.get(name, "").strip()
        if not value or any(ord(c) < 33 for c in value):
            raise SystemExit("SSH login profile needs a non-blank " + name + " without whitespace or control characters.")
    port = profile.get("port", 22)
    if isinstance(port, bool) or not isinstance(port, int) or not 0 < port < 65536:
        raise SystemExit("SSH login profile 'port' must be an integer from 1 to 65535.")
    password, key = profile.get("password", ""), profile.get("key", "").strip()
    if bool(password) == bool(key):
        raise SystemExit("SSH login profile requires exactly one of password or key.")
    if password and any(c in password for c in "\r\n\0"):
        raise SystemExit("SSH login profile password cannot contain line breaks or NUL.")
    if profile.get("key_passphrase") and not key:
        raise SystemExit("SSH login profile has a key passphrase without a key.")
    if profile.get("known_hosts"):
        if any(c in profile["known_hosts"] for c in "\r\n\0"):
            raise SystemExit("SSH login profile known_hosts must be a local file path.")
    return profile


def _connect(paramiko, profile=None):
    use_env = profile is None
    profile = profile if not use_env else {}
    host = os.environ.get("GC_SSH_HOST", "").strip() if use_env else profile["host"].strip()
    port_text = os.environ.get("GC_SSH_PORT", "22").strip() if use_env else profile.get("port", 22)
    port_text = port_text or "22"
    user = os.environ.get("GC_SSH_USER", "").strip() if use_env else profile["user"].strip()
    key_path = os.environ.get("GC_SSH_KEY", "").strip() if use_env else profile.get("key", "").strip()
    password = os.environ.get("GC_SSH_PASSWORD", "") if use_env else profile.get("password", "")
    missing = [name for name, value in (("GC_SSH_HOST", host), ("GC_SSH_USER", user)) if not value]
    if missing:
        raise SystemExit("Missing connection environment variable(s): " + ", ".join(missing))
    try:
        port = int(port_text)
        if not 0 < port < 65536:
            raise ValueError
    except ValueError:
        raise SystemExit("GC_SSH_PORT must be an integer from 1 to 65535")
    if key_path and password and not use_env:
        raise SystemExit("SSH login profile requires exactly one of password or key.")
    if (key_path or password) and any(c in key_path + password for c in "\r\n\0"):
        raise SystemExit("SSH credential value cannot contain line breaks or NUL.")

    client = paramiko.SSHClient()
    known_hosts = (os.environ.get("GC_SSH_KNOWN_HOSTS", "").strip() if use_env
                   else profile.get("known_hosts", "").strip())
    if known_hosts:
        if any(c in known_hosts for c in "\r\n\0"):
            raise SystemExit("Known-hosts value must be a local file path.")
        try:
            client.load_host_keys(os.path.expanduser(known_hosts))
        except (IOError, OSError) as exc:
            raise SystemExit(f"Unable to load the supplied known-hosts file: {type(exc).__name__}")
    if use_env:
        try:
            client.load_host_keys(os.path.expanduser("~/.ssh/known_hosts"))
        except (IOError, OSError):
            pass
    try:
        client.load_system_host_keys()
    except (IOError, OSError):
        pass
    if use_env and _truthy(os.environ.get("GC_SSH_TRUST_NEW_HOST")):
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    else:
        # Fail closed on an unknown host. AutoAddPolicy above is an explicit
        # operator opt-in for the lower-level environment interface only.
        client.set_missing_host_key_policy(paramiko.RejectPolicy())

    if not use_env and not key_path and not password:
        raise SystemExit("SSH login profile needs a password, or a key path for interactive passphrase entry.")
    if not key_path and not password:
        if not sys.stdin.isatty():
            raise SystemExit(
                "Set GC_SSH_PASSWORD or GC_SSH_KEY in the environment "
                "(or run interactively for a password prompt)."
            )
        password = getpass.getpass(f"SSH password for {user}@{host}: ")

    kwargs = {
        "hostname": host,
        "port": port,
        "username": user,
        "timeout": 20,
        "banner_timeout": 20,
        "auth_timeout": 20,
        "look_for_keys": False,
        "allow_agent": False,
    }
    if key_path:
        kwargs["key_filename"] = os.path.expanduser(key_path)
        passphrase = os.environ.get("GC_SSH_KEY_PASSPHRASE") if use_env else profile.get("key_passphrase")
        if passphrase:
            kwargs["passphrase"] = passphrase
    else:
        kwargs["password"] = password
    if key_path and not kwargs.get("passphrase") and not use_env:
        # Permit one private-key passphrase prompt before connecting; never log it.
        kwargs["passphrase"] = lambda: getpass.getpass(f"SSH key passphrase for {user}@{host}: ")

    try:
        client.connect(**kwargs)
    except Exception as exc:
        client.close()
        # Do not print environment values, paths from profiles or the password.
        message = str(exc).replace(host, "<ssh-host>")
        if user:
            message = message.replace(user, "<ssh-user>")
        if password:
            message = message.replace(password, "<redacted>")
        if key_path:
            message = message.replace(key_path, "<key-path>")
        raise SystemExit(f"SSH connection failed: {type(exc).__name__}: {message}")
    return client


def _execute(client, command, stdin_bytes, timeout):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    try:
        if stdin_bytes is not None:
            stdin.channel.sendall(stdin_bytes)
            stdin.channel.shutdown_write()
        out = stdout.read().decode("utf-8", "replace")
        err = stderr.read().decode("utf-8", "replace")
        rc = stdout.channel.recv_exit_status()
    finally:
        try:
            stdout.channel.close()
        except Exception:
            pass

    if out:
        sys.stdout.write(out)
        if not out.endswith("\n"):
            sys.stdout.write("\n")
    if err:
        sys.stderr.write(err)
        if not err.endswith("\n"):
            sys.stderr.write("\n")
    print(f"[remote exit code: {rc}]", file=sys.stderr)
    return rc


def _atomic_upload(client, local_path, remote_path, replace):
    import stat as statmod

    local_path = Path(local_path)
    if not local_path.is_file():
        raise SystemExit(f"Local file is not a regular file: {local_path}")
    if not remote_path.startswith("/"):
        raise SystemExit("Remote upload destination must be an absolute path")
    if not posixpath.basename(remote_path) or remote_path.endswith("/"):
        raise SystemExit("Remote upload destination must include a file name")

    sftp = client.open_sftp()
    temp_path = None
    try:
        try:
            existing = sftp.stat(remote_path)
        except FileNotFoundError:
            existing = None
        if existing is not None:
            if not statmod.S_ISREG(existing.st_mode):
                raise SystemExit(f"Refusing to replace a non-regular remote path: {remote_path}")
            if not replace:
                raise SystemExit(f"Remote path exists; refusing to overwrite: {remote_path}")
        try:
            parent_stat = sftp.stat(posixpath.dirname(remote_path))
        except FileNotFoundError:
            raise SystemExit("Remote parent directory does not exist")
        if not statmod.S_ISDIR(parent_stat.st_mode):
            raise SystemExit("Remote parent path is not a directory")

        temp_path = remote_path + ".upload-" + uuid.uuid4().hex
        with local_path.open("rb") as src:
            with sftp.open(temp_path, "wx") as dst:
                dst.set_pipelined(True)
                while True:
                    chunk = src.read(1024 * 1024)
                    if not chunk:
                        break
                    dst.write(chunk)
        size = local_path.stat().st_size
        remote_size = sftp.stat(temp_path).st_size
        if remote_size != size:
            raise RuntimeError(f"Upload size mismatch: local {size}, remote {remote_size}")
        sftp.chmod(temp_path, 0o644)
        # posix_rename is atomic and replaces the destination if it exists.
        # For a no-overwrite call we checked above; this helper is for this
        # user's task, not a multi-writer race-free file service.
        sftp.posix_rename(temp_path, remote_path)
        temp_path = None
    finally:
        if temp_path is not None:
            try:
                sftp.remove(temp_path)
            except Exception:
                pass
        sftp.close()
    print(f"Uploaded {size} bytes to {remote_path}")


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Run a shell command or atomically upload a file on the user's SSH server. "
            "For the profile handoff, use --stdin; the low-level connection environment "
            "variables remain supported."
        )
    )
    parser.add_argument("--stdin", action="store_true",
                        help="Read one completed login JSON profile from stdin. Unknown hosts are rejected.")
    parser.add_argument("--timeout", type=float, default=120,
                        help="Remote channel timeout in seconds (default: 120). A timeout is not proof the remote command stopped.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--command-file", metavar="LOCAL_FILE",
                       help="Upload-free remote bash script, executed via 'bash -s'.")
    group.add_argument("--upload", nargs=2, metavar=("LOCAL", "REMOTE_ABS"), help="Atomically upload a local regular file to a new absolute remote path.")
    parser.add_argument("--replace", action="store_true", help="With --upload, explicitly allow replacing an existing regular file.")
    parser.add_argument("command", nargs=argparse.REMAINDER,
                        help="With --, the remote shell command string. Read the command before using any mutation.")
    args = parser.parse_args()
    if not args.timeout > 0:
        parser.error("--timeout must be positive")
    if args.command_file == "-":
        parser.error("--command-file must be a local script file, not stdin")
    if args.upload and any(part == "-" for part in args.upload):
        parser.error("--upload must use a local file and remote path, not stdin")
    if args.replace and not args.upload:
        parser.error("--replace is only valid with --upload")

    command_text = args.command
    if command_text and command_text[0] == "--":
        command_text = command_text[1:]
    if args.command_file and command_text:
        parser.error("Use either --command-file or a command, not both")
    if not args.command_file and not args.upload and not command_text:
        parser.error("Provide a command after --, --command-file, or --upload")

    paramiko = _require_paramiko()
    if args.stdin:
        profile = _read_profile(sys.stdin.buffer)
        client = _connect(paramiko, profile)
        del profile
    else:
        client = _connect(paramiko)
    try:
        if args.upload:
            _atomic_upload(client, args.upload[0], args.upload[1], args.replace)
            return 0
        if args.command_file:
            script = Path(args.command_file).read_bytes()
            return _execute(client, "bash -s", script, args.timeout)
        return _execute(client, " ".join(command_text), None, args.timeout)
    except TimeoutError as exc:
        # OSError comes after this because TimeoutError subclasses it.
        print(f"Remote operation timed out: {exc}", file=sys.stderr)
        print("The remote command may still be running. Inspect before retrying.", file=sys.stderr)
        return 124
    except (OSError, paramiko.SSHException, EOFError) as exc:
        print(f"SSH operation failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        print("Check server state before retrying any command that may have changed files.", file=sys.stderr)
        return 1
    finally:
        client.close()


if __name__ == "__main__":
    raise SystemExit(main())
