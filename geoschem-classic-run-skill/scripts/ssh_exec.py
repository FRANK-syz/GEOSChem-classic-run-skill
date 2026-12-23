#!/usr/bin/env python3
"""Minimal SSH helper for the geoschem-classic-run-skill.

Requires paramiko. Credentials come from the caller's environment and are
never stored by this script:

  GC_SSH_HOST=...             required
  GC_SSH_PORT=22              optional
  GC_SSH_USER=...             required
  GC_SSH_PASSWORD=...         password, or
  GC_SSH_KEY=/path/to/key     private key path (optional GC_SSH_KEY_PASSPHRASE)
  GC_SSH_KNOWN_HOSTS=path     optional extra known-hosts file
  GC_SSH_TRUST_NEW_HOST=1     accept an unknown host key for this connection;
                              only after the user confirmed its fingerprint

Examples (placeholders, not real credentials):
  python ssh_exec.py --timeout 60 -- "pwd; id"
  python ssh_exec.py --timeout 300 --command-file probe.sh
  python ssh_exec.py --upload local_file /absolute/new/remote/path

The helper does not decide whether a remote write is authorized. Review that
before calling it. A timeout/connection drop can leave a remote command
running; inspect state before retrying any mutating action.
"""

import argparse
import getpass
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


def _connect(paramiko):
    host = os.environ.get("GC_SSH_HOST", "").strip()
    port_text = os.environ.get("GC_SSH_PORT", "22").strip() or "22"
    user = os.environ.get("GC_SSH_USER", "").strip()
    key_path = os.environ.get("GC_SSH_KEY", "").strip()
    password = os.environ.get("GC_SSH_PASSWORD", "")
    missing = [name for name, value in (("GC_SSH_HOST", host), ("GC_SSH_USER", user)) if not value]
    if missing:
        raise SystemExit("Missing connection environment variable(s): " + ", ".join(missing))
    try:
        port = int(port_text)
        if not 0 < port < 65536:
            raise ValueError
    except ValueError:
        raise SystemExit("GC_SSH_PORT must be an integer from 1 to 65535")

    client = paramiko.SSHClient()
    known_hosts = os.environ.get("GC_SSH_KNOWN_HOSTS", "").strip()
    if known_hosts:
        client.load_host_keys(os.path.expanduser(known_hosts))
    try:
        client.load_system_host_keys()
    except (IOError, OSError):
        pass
    if _truthy(os.environ.get("GC_SSH_TRUST_NEW_HOST")):
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    else:
        # Fail closed on an unknown host. This avoids silently trusting a
        # changed fingerprint. AutoAddPolicy above is an explicit per-run opt-in.
        client.set_missing_host_key_policy(paramiko.RejectPolicy())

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
        passphrase = os.environ.get("GC_SSH_KEY_PASSPHRASE")
        if passphrase:
            kwargs["passphrase"] = passphrase
    else:
        kwargs["password"] = password

    try:
        client.connect(**kwargs)
    except Exception as exc:
        client.close()
        # Do not print environment values or the password.
        raise SystemExit(f"SSH connection failed: {type(exc).__name__}: {exc}")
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
            "Connection details are read only from GC_SSH_* environment variables."
        )
    )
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
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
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
