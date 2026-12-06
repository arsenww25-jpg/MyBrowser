# MyBrowser — Lightweight Portable Browser Without Tracking

**MyBrowser** is a minimalist, fast, and fully portable web browser for Windows powered by the Chromium engine (WebView2) and written in Python. It requires no installation, collects zero telemetry, and keeps all your data strictly inside its own folder.

### Key Features
* **Complete Privacy & Anonymity.** No telemetry, background services, cloud sync, or user activity tracking.
* **True Portability.** All profile data (`BrowserData`) and downloaded files (`Downloads`) are saved right next to the `.exe` file. You can put it on a USB flash drive and run it on any Windows PC without installation.
* **Built-in Download Manager.** Shows real-time download progress in percentages along with the estimated time remaining.
* **Self-Contained Link Handling.** All links open strictly inside the browser window without launching external browsers like Chrome or Edge.
* **Minimalist Dark UI.** A clean top navigation bar with an address bar and quick bookmarks that keeps the focus on the web page.
* **Open Source.** Includes clean, readable Python source code (`browser.py`) that developers can inspect or use as a solid base for their own browser projects.

### How to Run
1. Extract the archive into any folder (or onto a USB flash drive).
2. Double-click **`Browser.exe`** to launch.
3. On the first run, the `Downloads` (for downloaded files) and `BrowserData` (for cache and sessions) folders will be automatically created in the same directory.

> **Note:** Since this application is built by an independent developer and lacks a paid Microsoft digital signature, Windows Defender (SmartScreen) may show a standard warning on the first launch. To open the browser, click **"More info" → "Run anyway"**. For full transparency, the complete source code is included with the release.

### For Developers (Running from Source)
The browser is built with Python using the `pywebview` library. To run or modify it yourself:

1. Install the required dependency:
```bash
pip install pywebview
```

2. Run the script:
```bash
python browser.py
```
