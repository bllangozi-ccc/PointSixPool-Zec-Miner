# PointSixPool Zec Miner · Windows x64

Official pool: https://pointsixpool.com · ZEC: https://pointsixpool.com/pools/zec

## Version 2.0.3 (one-click download)

Get the miner from https://pointsixpool.com/point6miner: choose Windows, enter your public wallet address or saved mining ID, and press **Get my configured miner**. Extract the zip and double-click **PointSixPool Miner**. Python and .NET are included; you need Windows 11 x64 with an AVX2 CPU and nothing else. See [oneclick/README.md](oneclick/README.md) for how the download is built.

What changed in 2.0.3:
- **Start Mining works:** the page sent a `region` field the miner refused ("Complete the miner setup fields"). Region is display only; all regions use the EU server.
- **Every click ran twice:** the page carried its script block twice. Fixed.
- **No built-in wallet:** the wallet field is empty unless your download filled it in.
- **Own window:** the miner opens in its own window with the .6 icon; closing it stops mining. The first run adds a desktop and Start-menu shortcut.
- **Non-stop** is the default run time (24, 12, 8, 4 and 1 hours remain).
- **RAM fit:** with too little free RAM for the chosen cores, the miner starts with as many as fit and says so.
- **Copy diagnostics** and **Report error** are built in; an unexpected failure saves a crash report and asks before sending its error code.
- **GPU:** marked as coming soon. This build mines on your CPU only.
- **No unsigned .exe:** the starter runs the bundled, signed Python, so antivirus has no unknown launcher to hold.

## Running from source

Use only an official published release from https://github.com/bllangozi-ccc/PointSixPool-Zec-Miner/releases. Unpublished CI artifacts remain development candidates. Windows 11 x64, AVX2 CPU, Python 3 and the official .NET 10 x64 runtime are required. At least 3 GiB free RAM is needed to start. No administrator rights are required. Install prerequisites from python.org and dotnet.microsoft.com only.

From source, double-click `Start-Miner.cmd` (it uses a bundled `runtime\python` if present, otherwise Python 3 and the .NET 10 runtime). It runs `p6launch.py`, which opens the miner in its own window. Enter your public receiving address or authorised registered ID, and WorkerName. Use the performance slider to select 1–4 available CPU threads, then press Start. Opening the app never starts mining. Stop ends the miner process tree; closing the application terminates its inherited child processes through a Windows Job Object.

Preset: `stratum+tcp://zec4.pointsixpool.com:3034` (MICRO). The UI does not offer an external pool field. This is not protection against modifying source code. Pool fee **0.6%**, MICRO minimum **0.001 ZEC**. Eligible PPLNS rewards require mature pool blocks; CPU electricity can cost more than earnings.

No Windows service, scheduled task, autorun, background updater, administrator elevation, SSH setup, private wallet key or recovery phrase is needed. The download is an unsigned portable beta, not an Authenticode-certified installer. No claim of SmartScreen or antivirus approval is made; do not disable protection.

GitHub-hosted checks build software and exercise non-mining tests only. They do not connect to mining pools or generate proof-of-work. Any solver computation and live-share qualification must run outside Actions on owner-authorised resources.

If Windows says `py is not recognised`, Python 3 may still be installed under `python`. In the extracted miner folder, try `python -B point6miner_ui.py`. The updated launcher checks both commands. If neither works, install Python 3 from the official Python website, reopen the command window, and retry. Do not type these Windows commands into the pool server’s PuTTY session.

The new native desktop executable is under development. Its main screen has Wallet Address, Worker Name, Coin ZEC and Start Mining; all mining requires explicit Start. The self-contained candidate bundles its Python GUI and .NET mining runtime, so users need no Python commands or separate runtime installation. It remains unpublished until Windows executable checks and pool-side qualification pass. No NiceHash code, binaries or personal settings are included.

Performance: Auto remains conservative, with a maximum of 4 CPU threads. Stop mining to select up to 12 threads manually; the miner checks available CPU threads and free RAM before starting. Twelve threads require at least 6.5 GiB available RAM. Start low and increase gradually. Thermal protection requires a detected supported sensor.
