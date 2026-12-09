"""MIM #1762, 2026-12-09: observe a running macOS native apply without touching it.

Inputs are a PID and a required command fragment. Stdout records the process
identity and its Darwin wait status. The application receipt is independently
verified by the native producer. The finite canary observes a non-child process.
"""

import argparse
import hashlib
import json
import os
import select
import subprocess
import sys
import time
from contextlib import closing

# Darwin sys/event.h; the Python select module may omit this Darwin extension.
NOTE_EXITSTATUS = 0x04000000


def identity(pid, required):
    """Pin ps's original start time and command without reporting command text."""
    raw = subprocess.check_output(["ps", "-ww", "-p", str(pid), "-o", "lstart=,command="])
    if required.encode() not in raw:
        raise ValueError("Unexpected process identity")
    return hashlib.sha256(raw).hexdigest()


def observe(pid, required):
    """Arm the native process event and block without sending any signal."""
    start = identity(pid, required)
    with closing(select.kqueue()) as queue:
        event = select.kevent(
            pid,
            filter=select.KQ_FILTER_PROC,
            flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
            fflags=select.KQ_NOTE_EXIT | NOTE_EXITSTATUS,
        )
        queue.control([event], 0, 0)
        if identity(pid, required) != start:
            raise ValueError("Process changed while arming its observer")
        print(json.dumps({"state": "observing", "pid": pid, "identity_sha256": start}), flush=True)
        (observed,) = queue.control([], 1)
    if (
        observed.ident != pid
        or observed.flags & select.KQ_EV_ERROR
        or not observed.fflags & select.KQ_NOTE_EXIT
    ):
        raise RuntimeError("Expected Darwin process exit event")
    code = os.waitstatus_to_exitcode(observed.data)
    print(
        json.dumps(
            {
                "state": "exited",
                "pid": pid,
                "identity_sha256": start,
                "wait_status": observed.data,
                "exit_code": code,
            }
        ),
        flush=True,
    )
    return code


def canary():
    """Observe an independently parented process with a predetermined nonzero outcome."""
    broker = subprocess.check_output([sys.executable, __file__, "--canary-broker"])
    if observe(int(broker.strip()), "--canary-leaf") != 23:
        raise RuntimeError("Canary exit code differs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pid", type=int)
    parser.add_argument("--command-fragment")
    parser.add_argument("--canary", action="store_true")
    parser.add_argument("--canary-broker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--canary-leaf", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.canary_broker:
        child = subprocess.Popen(
            [sys.executable, __file__, "--canary-leaf"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(child.pid)
    elif args.canary_leaf:
        time.sleep(5)
        sys.exit(23)
    elif args.canary:
        canary()
    elif args.pid is not None and args.command_fragment:
        observe(args.pid, args.command_fragment)
    else:
        parser.error("Select --canary or an original --pid and --command-fragment")
