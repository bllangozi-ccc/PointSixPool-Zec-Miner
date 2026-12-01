"""Build PointSixPool Miner for Windows: starter + read-me at the top, everything else in app\\ (owner 20261130).
usage: buildrel3.py V2_ZIP V2_SHA256 PY_EMBED_ZIP PY_SHA256 DOTNET_ZIP DOTNET_SHA512 LAUNCHER_EXE START_CMD OUT_ZIP [APP_FILES...]"""
import hashlib, os, sys, zipfile
v2, v2sha, pyz, pysha, dnz, dnsha, exe, cmd, out = sys.argv[1:10]; EXTRA = sys.argv[10:]
def check(path, want, algo):
    if want != "skip" and hashlib.new(algo, open(path, "rb").read()).hexdigest() != want.lower(): sys.exit("hash mismatch: " + path)
check(v2, v2sha, "sha256"); check(pyz, pysha, "sha256"); check(dnz, dnsha, "sha512")
DT = (2026, 11, 30, 12, 0, 0); A = "app/"
def put(z, name, data, mode=0o644):
    zi = zipfile.ZipInfo(name, DT); zi.external_attr = (0o100000 | mode) << 16; zi.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(zi, data, compresslevel=9)
with zipfile.ZipFile(out, "w") as z:
    put(z, os.path.basename(exe), open(exe, "rb").read(), 0o755)          # top-level starter (v2.0.3: PointSixPool Miner.cmd)
    with zipfile.ZipFile(v2) as s:
        names = s.namelist(); assert "Start-Miner.cmd" in names and "ui.html" in names and "point6miner_ui.py" in names
        for i in s.infolist():
            if i.is_dir() or i.filename.startswith("__pycache__/"): continue
            put(z, A + i.filename, open(cmd, "rb").read() if i.filename == "Start-Miner.cmd" else s.read(i))
    for f in EXTRA:
        put(z, A + os.path.basename(f), open(f, "rb").read())
    with zipfile.ZipFile(pyz) as s:
        pth = [n for n in s.namelist() if n.endswith("._pth")]; assert len(pth) == 1, pth
        for i in s.infolist():
            if i.is_dir(): continue
            data = s.read(i)
            if i.filename == pth[0]:   # the app folder (two levels up) must be importable: point6miner_ui imports its helpers
                t = data.decode("utf-8").replace("\r\n", "\n").rstrip("\n").split("\n"); assert "." in t, t
                t.insert(t.index(".") + 1, "..\\..")
                data = ("\r\n".join(t) + "\r\n").encode()
            put(z, A + "runtime/python/" + i.filename, data)
    with zipfile.ZipFile(dnz) as s:
        for i in s.infolist():
            if not i.is_dir(): put(z, A + "runtime/dotnet/" + i.filename, s.read(i))
print(out, hashlib.sha256(open(out, "rb").read()).hexdigest())
