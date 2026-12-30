"""Issue #48: standalone ACP v1 stdio probe, using the installed adapter."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from queue import Empty, Queue
import shutil
import subprocess
from threading import Lock, Thread
from time import monotonic, sleep


PROMPT = "Do not use tools. Reply with only ACP-OK."


def run(args, log):
    started = monotonic()
    lock = Lock()

    def record(event, **fields):
        with lock:
            row = {"utc": datetime.now(timezone.utc).isoformat(),
                   "elapsed_s": round(monotonic() - started, 6), "event": event}
            print(json.dumps({**row, **fields}), file=log, flush=True)

    adapter = shutil.which("codex-acp")
    codex = shutil.which("codex.exe") or shutil.which("codex")
    if not adapter or not codex:
        raise RuntimeError("codex-acp and codex must be on PATH")
    env = {**os.environ, "CODEX_PATH": codex, "INITIAL_AGENT_MODE": "workspace-write"}
    for executable, expected in ((codex, "codex-cli 0.173.0"),
                                 (adapter, "@agentclientprotocol/codex-acp 2.13.0")):
        version = subprocess.check_output([executable, "--version"], env=env, text=True).strip()
        record("version", version=version)
        if version != expected:
            raise RuntimeError(f"Expected {expected}, got {version}")

    inbox = Queue()
    with subprocess.Popen([adapter], env=env, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True, encoding="utf-8", errors="replace") as process:
        record("process_started")

        def read_stdout():
            try:
                for line in process.stdout:
                    message = json.loads(line)
                    update = message.get("params", {}).get("update", {})
                    record("stdout_message", id=message.get("id"), method=message.get("method"),
                           update=update.get("sessionUpdate"), error="error" in message,
                           stop_reason=message.get("result", {}).get("stopReason"))
                    if "id" in message:
                        inbox.put(message)
                record("stdout_eof")
            except (OSError, ValueError) as exc:
                record("stdout_read_error", error=type(exc).__name__)
            finally:
                inbox.put(None)

        def read_stderr():
            for line in process.stderr:
                record("stderr_line", text=line.rstrip("\r\n"))
            record("stderr_eof")

        readers = [Thread(target=read_stdout), Thread(target=read_stderr)]
        for reader in readers:
            reader.start()

        def send(message):
            process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
            process.stdin.flush()

        def request(request_id, method, params):
            record("request", method=method, id=request_id)
            send({"id": request_id, "method": method, "params": params})
            deadline = monotonic() + 90
            while True:
                try:
                    message = inbox.get(timeout=max(0, deadline - monotonic()))
                except Empty:
                    raise RuntimeError(f"{method} response timeout") from None
                if message is None:
                    raise RuntimeError(f"stdout ended before {method} response")
                if "method" in message:
                    # This probe requests no tools. Stop if human authorization is needed.
                    raise RuntimeError(f"Unexpected adapter request: {message['method']}")
                if message["id"] == request_id:
                    if "error" in message:
                        record("rpc_error", method=method, code=message["error"].get("code"))
                        raise RuntimeError(f"{method} returned an ACP error")
                    return message["result"]

        stop_reason = None
        timed_out = False
        try:
            hello = request(1, "initialize", {"protocolVersion": 1, "clientCapabilities": {}})
            record("negotiated", protocol=hello["protocolVersion"], agent=hello.get("agentInfo"))
            if hello["protocolVersion"] != 1:
                raise RuntimeError("ACP v1 was not negotiated")
            session = request(2, "session/new", {"cwd": str(Path.cwd()), "mcpServers": []})
            result = request(3, "session/prompt", {
                "sessionId": session["sessionId"],
                "prompt": [{"type": "text", "text": PROMPT}],
            })
            stop_reason = result["stopReason"]
            record("prompt_result", result=result)
            sleep(args.delay)
        finally:
            record("stdin_close_begin")
            try:
                process.stdin.close()
            except BrokenPipeError:
                record("stdin_broken_pipe")
            record("stdin_close_end")
            try:
                exit_code = process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                timed_out = True
                record("wait_timeout_kill")
                process.kill()
                exit_code = process.wait()
            record("process_wait_returned", exit_code=exit_code, stop_reason=stop_reason,
                   timed_out=timed_out)
            for reader in readers:
                reader.join(timeout=10)
            if any(reader.is_alive() for reader in readers):
                record("reader_join_timeout")
                # On Windows a child of the launcher can keep a pipe open.
                # Exit the diagnostic without blocking in Popen's stream cleanup.
                os._exit(1)
            record("readers_joined")
    record("streams_closed")
    return 0 if stop_reason == "end_turn" and exit_code == 0 and not timed_out else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--delay", type=float, choices=(0, 3), default=0)
    args = parser.parse_args()
    with args.log.open("x", encoding="utf-8") as log:
        return run(args, log)


if __name__ == "__main__":
    raise SystemExit(main())
