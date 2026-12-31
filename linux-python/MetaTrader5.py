"""MetaTrader5.py : MetaTrader 5 for Linux's own Python. Put this folder into PYTHONPATH and leave your script as it is.
This is not MetaQuotes' package. It passes each call to bridge.py, which asks the real package in the Windows Python:  mt5-python --bridge"""
import os, threading
from collections import namedtuple
from multiprocessing.connection import Client

__version__ = "bridge"
_c = None; _const = {}; _kinds = {}; _one = threading.Lock()

def _ask(name, *a, **k):
    global _c
    with _one:
        if _c is None:
            key = os.environ.get("MT5_BRIDGE_KEY") or open(os.path.expanduser("~/.mt5-bridge")).read().strip()
            _c = Client(("127.0.0.1", int(os.environ.get("MT5_BRIDGE_PORT", "8228"))), authkey=key.encode())
        _c.send((name, a, k)); ok, x = _c.recv()
    if not ok: raise RuntimeError(x)
    return _back(x)

def _back(x):
    if not isinstance(x, tuple): return x
    if x[0] == "many": return tuple(_back(v) for v in x[1])
    names = tuple(n for n, _ in x[2]); kind = _kinds.get((x[1], names)) or _kinds.setdefault((x[1], names), namedtuple(x[1], names))
    return kind(*(_back(v) for _, v in x[2]))

def initialize(*a, **k):
    """The bridge holds the connection. With a path or a login the call is passed on."""
    try: return bool(_ask("initialize", *a, **k)) if a or k else _ask("terminal_info") is not None
    except OSError: return False

def shutdown():
    """Closes this script's line to the bridge, not the bridge's line to the terminal."""
    global _c
    if _c is not None: _c.close(); _c = None

def last_error():
    try: return _ask("last_error")
    except OSError: return (-10005, "The bridge is not running: mt5-python --bridge")

def __getattr__(name):                       # everything else: a constant, or a call that is passed on
    if name.startswith("_"): raise AttributeError(name)
    if not _const: _const.update(_ask(""))
    return _const[name] if name in _const else lambda *a, **k: _ask(name, *a, **k)
