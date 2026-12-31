"""bridge.py : lets Linux's own Python use MetaTrader 5. Start it with:  mt5-python --bridge
It runs in the Windows Python beside the terminal, does the calls that MetaTrader5.py (the file beside this one) passes on, and sends back what came.
It listens on this machine only, and answers only to whoever holds the key in ~/.mt5-bridge."""
import os, threading
from multiprocessing import AuthenticationError
from multiprocessing.connection import Listener
import MetaTrader5 as mt5

PORT = int(os.environ.get("MT5_BRIDGE_PORT", "8228")); KEY = os.environ["MT5_BRIDGE_KEY"].encode()
CONST = {k: v for k, v in vars(mt5).items() if k.isupper() and isinstance(v, int)}   # TIMEFRAME_H1 and the like
ONE = threading.Lock()                                                                # the package does one thing at a time

def plain(x):
    """The package answers in classes that exist on Windows only: send their names and values."""
    if hasattr(x, "_asdict"): return ("row", type(x).__name__, [(k, plain(v)) for k, v in x._asdict().items()])
    if isinstance(x, tuple): return ("many", [plain(v) for v in x])
    return x

def call(name, a, k):
    f = getattr(mt5, name)
    do = (lambda: f(*a, **k)) if k else (lambda: f(*a))                               # order_send refuses even an empty **{}
    r = do()
    if r is None and name not in ("order_send", "last_error", "shutdown") and mt5.last_error()[0] <= -10000:   # the terminal was restarted
        if mt5.initialize(): r = do()                                                  # an order is never sent a second time
    return r

def serve(c):
    try:
        while True:
            name, a, k = c.recv()
            try:
                if name.startswith("_"): raise AttributeError(name)
                with ONE: r = plain(call(name, a, k)) if name else CONST
                c.send((True, r))
            except Exception as e: c.send((False, f"{type(e).__name__}: {e}"))
    except (EOFError, OSError): pass
    finally: c.close()

if not mt5.initialize(): raise SystemExit(f"No connection to the terminal: {mt5.last_error()}")
with Listener(("127.0.0.1", PORT), authkey=KEY) as door:
    print(f"The bridge is open on port {PORT}, this machine only")
    while True:
        try: c = door.accept()
        except (AuthenticationError, EOFError, OSError): continue                      # a wrong key
        threading.Thread(target=serve, args=(c,), daemon=True).start()
