"""Platform-independent checks for the Windows v2 interface (no mining, no network).

Guards the bugs fixed in v2.0.3: the page sent a `region` field the miner refuses ("Complete the miner setup
fields"), the script block was included twice (every click ran twice), and a real wallet address was the default.
Run: python windows/test_ui_static.py
"""
import py_compile, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ui = (HERE / "ui.html").read_text(encoding="utf-8")
server = (HERE / "point6miner_ui.py").read_text(encoding="utf-8")
launch = HERE / "p6launch.py"
checks = []


def check(ok, label):
    if not ok:
        raise AssertionError(label)
    checks.append(label)


check(ui.count('<script nonce="NONCE">') == 1, "the page carries exactly one script block")
body = re.search(r"var body=\{([^}]*)\}", ui)
check(body is not None, "the Start request body is defined")
sent = set(re.findall(r"(\w+):", body.group(1)))
need = re.search(r"set\(value\)!=\{([^}]*)\}", server)
check(need is not None, "the miner declares its Start fields")
required = set(re.findall(r"'(\w+)'", need.group(1)))
check(sent == required, "page sends exactly the fields the miner accepts: %s" % sorted(required))
check(not re.search(r'id="idin" value="t1[1-9A-HJ-NP-Za-km-z]{20,}', ui), "no real wallet address is the default")
check('value="0" selected>Non-stop' in ui, "Non-stop is the default run time")
check("GPU enabled" not in ui, "no GPU switch that does nothing")
for path in ("/api/diagnostics", "/api/report"):
    check(path in ui and path in launch.read_text(encoding="utf-8"), "page and start-up module agree on " + path)
py_compile.compile(str(launch), doraise=True)
check(True, "p6launch.py compiles")
print("\n".join("ok  " + c for c in checks))
print("%d checks passed" % len(checks))
