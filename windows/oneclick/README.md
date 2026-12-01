# One-click Windows download (v2.0.3)

This is how the Windows download on https://pointsixpool.com/point6miner is put together. Users need **nothing installed**: Python and .NET are bundled.

## What the zip contains

```
PointSixPool Miner.cmd   starter: opens the miner with the bundled, signed Python (no unsigned .exe)
READ-ME-FIRST.txt        steps and the user's public details
app/                     the v2 package (windows/ in this repo) plus:
  p6launch.py            start-up: own window, close-to-stop, Non-stop, RAM fit, diagnostics, crash reports, shortcuts
  miner_report.py        report sender (support form, returns a reference)
  pointsixpool.ico       icon for the desktop and Start-menu shortcuts
  runtime/python/        Python 3.14.10 embeddable (python.org), sha256 90905e64a840557d8c1bc4f5b74db3d7ee85e3ffb217611cac1c7813acea4159
  runtime/dotnet/        .NET 10.0.15 runtime win-x64 (Microsoft), sha512 checked against Microsoft's releases.json (starts 06f0bedd59ae4ac722ada805a6d6bbf605bcdc790c71f59b7003878072902b5c)
```

`build_release.py` builds the zip from the pinned v2 package and the two verified runtime zips. The embeddable Python's `._pth` file gains one line, `..\..`, so the app folder is importable.

## Why there is no .exe launcher

An unsigned launcher .exe was held by AVG's CyberCapture ("needs a closer look") on every new build, and AVG also stopped the miner that it had started. The starter is a two-line command file that runs `pythonw.exe`, which is signed by the Python Software Foundation. A signed .exe can return once the project has a code-signing certificate.

## Per-user download

The site streams the pinned zip and changes only `app/ui.html`, filling in the user's **public** wallet address or registered mining ID, worker name and region, and adds `app/point6miner-settings.json` and `READ-ME-FIRST.txt`. No private keys, passwords or recovery phrases are ever included. Pinned engine files (WINDOWS-PINS.json) are never modified.

## First run

The miner opens in its own window (Microsoft Edge app mode with a separate profile); closing the window stops mining. The first run adds a **PointSixPool Miner** shortcut with the .6 icon to the desktop and Start menu. A desktop shortcut the user deletes is not recreated.

## Reports

**Copy diagnostics** copies the app version, Windows version, hardware summary, status and counters. **Report error** sends the error code (P6M-E1xx) and counters through `miner_report.py`. An unexpected failure saves a local crash report and asks before sending code **P6M-E190**. No wallet, mining ID, worker name, credentials or logs are sent.
