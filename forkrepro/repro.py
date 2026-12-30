import os
import signal
import subprocess
import sys

import forkrepro

CASES = [  # (called in the parent before fork, called in the child)
    ("nothing", "noop"),
    ("noop", "noop"),
    ("block_on_noop", "noop"),
    ("block_on_noop", "block_on_noop"),
    ("nothing", "block_on_sleep"),
    ("block_on_sleep", "block_on_sleep"),
]


def run_case(parent, child):
    if parent != "nothing":
        getattr(forkrepro, parent)()
    pid = os.fork()
    if pid == 0:
        signal.alarm(10)  # kills a hung child
        getattr(forkrepro, child)()
        os._exit(0)
    _, status = os.waitpid(pid, 0)
    code = os.waitstatus_to_exitcode(status)
    result = {0: "ok", -signal.SIGALRM: "HUNG"}.get(code, f"error ({code})")
    print(f"parent: {parent:14}  child: {child:14}  -> {result}", flush=True)


if len(sys.argv) > 1:
    run_case(*sys.argv[1:])
else:
    # A fresh interpreter per case: the runtime can't be reset.
    for case in CASES:
        subprocess.run([sys.executable, __file__, *case], check=True)
