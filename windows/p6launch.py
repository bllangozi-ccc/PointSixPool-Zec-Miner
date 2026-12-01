"""PointSixPool Miner v2.0 for Windows: start-up, app window, diagnostics and crash reports (owner 20261130).

* Opens the miner in its own window (Microsoft Edge app mode with a separate profile). Closing that window stops
  mining and exits, like a normal desktop miner. Without Edge, the default browser is used and a small dialog
  stays open as the stop control.
* The window is opened by a helper started *before* point6miner_ui joins its kill-on-close job, so the browser is
  never inside that job and stopping the miner cannot close the person's browser.
* Copy diagnostics / Report error: only the error code, engine status, counters, thread count and app version.
  No wallet, mining ID, worker name, credentials or logs are ever included. Reports go through the tested
  miner_report module (the site's support form) and return a reference.
* An unexpected failure saves a crash report on this PC and offers to send its error code.
"""
import ctypes, importlib.util, json, os, platform, re, signal, subprocess, sys, threading, time, traceback, _thread, webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERSION = "2.0.3"
HOME = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "PointSixPool" / "Miner"
TITLE = "PointSixPool Miner"
_DN = ROOT / "runtime" / "dotnet"
if (_DN / "dotnet.exe").is_file():
    os.environ["PATH"] = str(_DN) + os.pathsep + os.environ.get("PATH", "")
    for _k, _v in (("DOTNET_ROOT", str(_DN)), ("DOTNET_MULTILEVEL_LOOKUP", "0"), ("DOTNET_CLI_TELEMETRY_OPTOUT", "1"),
                   ("DOTNET_NOLOGO", "1"), ("PYTHONNOUSERSITE", "1")):
        os.environ[_k] = _v


def _box(text, flags=0x40):            # MB_ICONINFORMATION; returns the button pressed
    try:
        return ctypes.windll.user32.MessageBoxW(None, text, TITLE, flags | 0x10000)   # MB_SETFOREGROUND
    except Exception:
        print(text, flush=True); return 1


def _edge():
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
        if base:
            p = Path(base) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
            if p.is_file():
                return str(p)
    try:
        import winreg
        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(hive, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe") as k:
                    v = winreg.QueryValue(k, None)
                    if v and Path(v).is_file():
                        return v
            except OSError:
                pass
    except ImportError:
        pass
    return None


def _window_size():
    try:
        u = ctypes.windll.user32; w, h = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
        return min(1400, int(w * 0.9)), min(940, int(h * 0.88))
    except Exception:
        return 1280, 860


# ---- helper process: lives outside the miner's job, shows the window and reports when it closes ----
if len(sys.argv) > 1 and sys.argv[1] == "--window-helper":
    url = sys.stdin.readline().strip()
    if not url.startswith("http://127.0.0.1:"):
        sys.exit(0)
    edge = _edge()
    if edge:
        prof = HOME / "window"; prof.mkdir(parents=True, exist_ok=True)
        w, h = _window_size()
        t0 = time.monotonic()
        try:
            p = subprocess.Popen([edge, "--app=" + url, "--user-data-dir=" + str(prof), "--window-size=%d,%d" % (w, h),
                                  "--no-first-run", "--no-default-browser-check", "--disable-sync", "--disable-features=msEdgeSidebarV2"])
            p.wait()
            if time.monotonic() - t0 > 4:        # a real window that the person closed (not a hand-off to one already open)
                print("closed", flush=True)
            sys.exit(0)
        except OSError:
            pass
    webbrowser.open(url)
    _box("PointSixPool Miner is open in your web browser.\n\nKeep this message open while mining. Press OK to stop mining and close the miner.")
    print("closed", flush=True)
    sys.exit(0)


# ---- desktop and Start menu shortcuts ----
def _shortcuts():
    """Create 'PointSixPool Miner' shortcuts once; keep them pointing at the newest extracted copy.
    If the person deleted the desktop shortcut, it is not put back."""
    if os.name != "nt":
        return
    import ctypes.wintypes as W
    pyw = ROOT / "runtime" / "python" / "pythonw.exe"; ico = ROOT / "pointsixpool.ico"
    if not pyw.is_file():
        return
    class GUID(ctypes.Structure):
        _fields_ = [("a", ctypes.c_ulong), ("b", ctypes.c_ushort), ("c", ctypes.c_ushort), ("d", ctypes.c_ubyte * 8)]
    ole = ctypes.windll.ole32; shell = ctypes.windll.shell32
    def guid(t):
        g = GUID(); ole.CLSIDFromString(ctypes.c_wchar_p(t), ctypes.byref(g)); return g
    def folder(csidl):
        buf = ctypes.create_unicode_buffer(520)
        return Path(buf.value) if shell.SHGetFolderPathW(None, csidl, None, 0, buf) == 0 and buf.value else None
    def method(obj, index, *argtypes):
        vt = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
        return ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *argtypes)(vt[index])
    def make(path):
        link = ctypes.c_void_p()
        if ole.CoCreateInstance(ctypes.byref(guid("{00021401-0000-0000-C000-000000000046}")), None, 1,
                                ctypes.byref(guid("{000214F9-0000-0000-C000-000000000046}")), ctypes.byref(link)) != 0:
            return False
        try:
            method(link, 20, W.LPCWSTR)(link, str(pyw))                                   # SetPath
            method(link, 11, W.LPCWSTR)(link, '-B "' + str(ROOT / "p6launch.py") + '"')  # SetArguments
            method(link, 9, W.LPCWSTR)(link, str(ROOT))                                   # SetWorkingDirectory
            method(link, 7, W.LPCWSTR)(link, "PointSixPool Miner: Zcash CPU mining")      # SetDescription
            if ico.is_file():
                method(link, 17, W.LPCWSTR, ctypes.c_int)(link, str(ico), 0)              # SetIconLocation
            pf = ctypes.c_void_p()
            if method(link, 0, ctypes.c_void_p, ctypes.c_void_p)(link, ctypes.byref(guid("{0000010B-0000-0000-C000-000000000046}")), ctypes.byref(pf)) != 0:
                return False
            try:
                return method(pf, 6, W.LPCWSTR, W.BOOL)(pf, str(path), True) == 0       # IPersistFile::Save
            finally:
                method(pf, 2)(pf)
        finally:
            method(link, 2)(link)
    try:
        ole.CoInitialize(None)
        HOME.mkdir(parents=True, exist_ok=True); mark = HOME / "desktop-shortcut-made"
        desk, menu = folder(0x10), folder(0x02)          # CSIDL_DESKTOPDIRECTORY, CSIDL_PROGRAMS
        if desk:
            d = desk / "PointSixPool Miner.lnk"
            if d.exists() or not mark.exists():
                if make(d):
                    mark.write_text(str(ROOT), encoding="utf-8")
        if menu:
            make(menu / "PointSixPool Miner.lnk")
    except Exception:
        pass


# ---- the miner itself ----
def _load(name):
    spec = importlib.util.spec_from_file_location(name, str(ROOT / (name + ".py")))
    mod = importlib.util.module_from_spec(spec); sys.modules[name] = mod; spec.loader.exec_module(mod)
    return mod


def _clean_type(e):
    n = type(e).__name__
    return n if re.fullmatch(r"[A-Za-z.]{1,80}", n) else "UnrecognizedError"


def _crash(e, where):
    code = "P6M-E190"
    path = None
    try:
        d = HOME / "crash-reports"; d.mkdir(parents=True, exist_ok=True)
        path = d / time.strftime("crash-%Y%m%d-%H%M%S.txt")
        path.write_text("PointSixPool Miner " + VERSION + " crash report (" + code + ")\n"
                        + "Windows " + platform.release() + " " + platform.version() + " · " + platform.machine() + "\n"
                        + "Where: " + where + "\n\n" + "".join(traceback.format_exception(e)), encoding="utf-8")
    except Exception:
        path = None
    ans = _box("PointSixPool Miner stopped unexpectedly (" + code + " · " + _clean_type(e) + ").\n\n"
               + ("A crash report was saved on this PC:\n" + str(path) + "\n\n" if path else "")
               + "Send the error code to PointSixPool? Only the code, error type and app version are sent: "
                 "no wallet, mining ID or files.", 0x04 | 0x10)      # MB_YESNO | MB_ICONERROR
    if ans == 6:
        try:
            mr = _load("miner_report")
            ref = mr.submit({"error_code": code, "error_type": _clean_type(e), "version": VERSION})
            _box("Report received. Reference: " + ref)
        except Exception as x:
            _box("The report was not confirmed: " + str(x)[:300], 0x30)


def main():
    held = {}
    try:
        helper = subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()), "--window-helper"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    except OSError:
        helper = None

    def window_open(url, *a, **k):
        if helper is None:
            return False
        try:
            helper.stdin.write(url + "\n"); helper.stdin.flush(); helper.stdin.close()
        except (OSError, ValueError):
            return False

        def watch():
            try:
                if helper.stdout.readline().strip() != "closed":
                    return
            except Exception:
                return
            _thread.interrupt_main()               # point6miner_ui.main() stops mining and exits on this
            time.sleep(8)                          # still here: stop the engine and leave anyway
            try:
                held["ui"].stop()
            except Exception:
                pass
            os._exit(0)
        threading.Thread(target=watch, daemon=True).start()
        return True

    webbrowser.open = window_open
    signal.signal(signal.SIGINT, signal.default_int_handler)   # so the window-closed interrupt is always handled
    ui = _load("point6miner_ui"); held["ui"] = ui
    mr = _load("miner_report")
    run = {"hours": 0}
    note = {"text": "", "error": ""}
    opt0, start0 = ui.options, ui.start

    def options(value):
        if not isinstance(value, dict):
            return opt0(value)
        val = dict(value); nonstop = val.get("hours") == 0
        if nonstop:
            val["hours"] = 24                      # the miner's own checks use 1-24 h; non-stop simply never ends
        note["text"] = ""
        try:
            v = opt0(val)
        except ValueError as e:
            want = val.get("threads")
            if not str(e).startswith("Not enough available RAM") or type(want) is not int or want < 2:
                raise
            free = ui.free_memory_kib(); fit = 1 + (free - 1024 * 1024) // (512 * 1024)
            if not 1 <= fit < want:
                raise
            val["threads"] = int(fit); v = opt0(val)
            note["text"] = ("Started with %d of %d cores: %.1f GB of RAM is free. Close apps or browser tabs, "
                            "then stop and start again to use more cores." % (fit, want, free / 1024 ** 2))
        if nonstop:
            v["hours"] = 24 * 365 * 10
        return v
    ui.options = options

    def start(value):
        try:
            start0(value)
        except ValueError as e:
            note["error"] = str(e)[:250]; raise
        note["error"] = ""
        run["hours"] = 0 if (isinstance(value, dict) and value.get("hours") == 0) else (value.get("hours", 0) if isinstance(value, dict) else 0)
    ui.start = start

    def summary():
        with ui.LOCK:
            st = dict(ui.STATE)
        hw = "%d CPU threads" % len(ui.available_cpus())
        try:
            hw += ", AVX2 " + ("yes" if ui.has_avx2() else "no")
        except Exception:
            pass
        lines = ["PointSixPool Miner " + VERSION + " · Windows " + platform.release() + " (" + platform.version() + ")",
                 "Hardware: " + hw + " · threads used: " + str(ui.THREADS),
                 "Status: " + str(st.get("state", ""))[:250],
                 "Running: " + ("yes" if st.get("running") else "no") + " · sessions " + str(st.get("sessions", 0))
                 + " · accepted " + str(st.get("accepted", 0)) + " · rejected " + str(st.get("rejected", 0))
                 + " · uncertain " + str(st.get("uncertain", 0)),
                 "Run: " + ("non-stop" if run["hours"] == 0 else str(run["hours"]) + " h")
                 + (" · last start error: " + note["error"] if note["error"] else "") + (" · " + note["text"] if note["text"] else ""),
                 "No wallet, mining ID, worker name or credentials are included."]
        return "\n".join(lines)

    def report_value():
        with ui.LOCK:
            st = dict(ui.STATE)
        text = str(st.get("state", ""))
        code = re.search(r"P6M-E\d{3}", text)
        if not code:
            return None
        v = {"error_code": code.group(), "version": VERSION, "threads": int(ui.THREADS), "run_hours": int(run["hours"] or 0),
             "accepted": int(st["accepted"]), "rejected": int(st["rejected"]), "uncertain": int(st["uncertain"]),
             "elapsed_seconds": int(max(0, time.monotonic() - ui.START_T)) if ui.START_T else 0}
        m = re.search(r"Engine exit (-?\d+)", text)
        if m: v["engine_exit"] = int(m.group(1))
        m = re.search(r"Engine exit -?\d+ · ([A-Za-z.]{1,80})(?:\.| ·)", text)
        if m: v["error_type"] = m.group(1)
        m = re.search(r" · (solver-exit|solver-start|solver-affinity|solver-io|engine-error)(?=\.| ·)", text)
        if m: v["engine_reason"] = m.group(1)
        m = re.search(r" · solver exit (-?\d+)", text)
        if m: v["solver_exit"] = int(m.group(1))
        return v

    H = ui.Handler; get0, post0 = H.do_GET, H.do_POST
    sh0, reply0 = H.send_header, H.reply

    def send_header(self, k, v):
        if k == "Content-Security-Policy" and "img-src" not in v:
            v = v + "; img-src data:"              # lets the window show the .6 icon (an inline image only)
        return sh0(self, k, v)

    def reply(self, code, value, html=False):
        if not html and code == 200 and self.path == "/api/status" and isinstance(value, dict):
            value = {**value, "p6_note": note["text"] if value.get("running") else ""}
        return reply0(self, code, value, html)
    H.send_header, H.reply = send_header, reply
    busy = threading.Lock()

    def do_GET(self):
        if self.path == "/api/diagnostics":
            if not self.allowed():
                return self.reply(403, {"error": "Local session verification required."})
            return self.reply(200, {"summary": summary()})
        return get0(self)

    def do_POST(self):
        if self.path == "/api/report":
            if not self.allowed():
                return self.reply(403, {"error": "Local session verification required."})
            n = int(self.headers.get("Content-Length", "0") or 0)
            if not 0 < n <= 64:
                return self.reply(400, {"error": "Invalid request."})
            self.rfile.read(n)
            v = report_value()
            if v is None:
                return self.reply(400, {"error": "No miner error code to report yet. Use Copy diagnostics, or pointsixpool.com/report-error."})
            if not busy.acquire(blocking=False):
                return self.reply(409, {"error": "A report is already being sent."})
            try:
                return self.reply(200, {"reference": mr.submit(v)})
            except (mr.ReportError, ValueError) as e:
                return self.reply(400, {"error": str(e)[:300]})
            finally:
                busy.release()
        return post0(self)
    H.do_GET, H.do_POST = do_GET, do_POST

    threading.Thread(target=_shortcuts, daemon=True).start()
    sys.argv = [str(ROOT / "point6miner_ui.py")]
    ui.main()


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except KeyboardInterrupt:
        pass
    except BaseException as e:
        _crash(e, "start-up or main loop")
        sys.exit(1)
