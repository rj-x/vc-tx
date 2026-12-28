"""Read/write tracer for campaign modules (Programme Plan A0, B-0.i).

`backtest/run.py` puts this directory on PYTHONPATH and sets VC_TRACE_OUT.
Every file a module process opens is logged as one line, "r<TAB>path" or
"w<TAB>path", so the run can (a) check that no module read a file its
entry in docs/ARTIFACT_GRAPH.yaml does not declare and (b) record what
each module wrote. With VC_TRACE_OUT unset this file does nothing.
"""
import os
import sys

_out = os.environ.get("VC_TRACE_OUT")
if _out:
    _seen = set()
    _fh = open(_out, "a", buffering=1)
    _root = os.environ.get("VC_TRACE_ROOT", os.getcwd())

    def _hook(event, args):
        if event not in ("open", "os.rename") \
                or os.environ.get("VC_TRACE_PAUSE"):
            return
        if event == "os.rename":
            # an atomic write: tmp file renamed over the real path
            try:
                p = os.path.abspath(os.fsdecode(args[1]))
            except Exception:
                return
            if p.startswith(_root) and ("w", p) not in _seen:
                _seen.add(("w", p))
                try:
                    _fh.write(f"w\t{p}\n")
                except Exception:
                    pass
            return
        if event != "open":
            return
        path, mode = args[0], args[1]
        if not isinstance(path, (str, bytes, os.PathLike)):
            return
        try:
            p = os.path.abspath(os.fsdecode(path))
        except Exception:
            return
        if not p.startswith(_root):
            return
        if isinstance(mode, str):
            kind = "w" if any(c in mode for c in "wax+") else "r"
        else:
            # os.open() passes no mode string; flags are in args[2]
            fl = args[2] if len(args) > 2 and isinstance(args[2], int) else 0
            kind = "w" if fl & (os.O_WRONLY | os.O_RDWR | os.O_CREAT) else "r"
        key = (kind, p)
        if key in _seen:
            return
        _seen.add(key)
        try:
            _fh.write(f"{kind}\t{p}\n")
        except Exception:
            pass

    sys.addaudithook(_hook)
