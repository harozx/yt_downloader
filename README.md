# 🎬 YT Downloader

A web-based YouTube downloader with a modern UI, batch downloads, multi-threaded acceleration, and playlist/channel support.

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0+-000000?style=flat-square&logo=flask&logoColor=white)
![yt--dlp](https://img.shields.io/badge/yt--dlp-latest-FF0000?style=flat-square&logo=youtube&logoColor=white)

## ✨ Features

- 📥 **Video download** — Best quality MP4 with configurable max resolution
- 🎵 **Audio extraction** — MP3 at 192kbps via FFmpeg
- 📋 **Batch download** — Paste multiple URLs, one per line
- 🔗 **Smart URL parsing** — Paste messy share text, auto-extracts the clean URL
- ⚡ **Multi-threaded** — aria2c integration (5 connections per file, IDM-like speed)
- 📂 **Playlist & Channel** — Auto-expand playlist/channel URLs into individual videos
- 🔍 **Playlist scanner** — Preview all videos before downloading, see which are already downloaded
- 🔄 **Skip duplicates** — Automatically skips already-downloaded videos
- 🎯 **Quality selection** — Choose max resolution (360p / 480p / 720p / 1080p / best)
- 🧵 **Concurrent downloads** — Configurable thread count for batch jobs
- 📊 **Real-time progress** — Server-Sent Events (SSE) for live download tracking
- 📁 **Custom download folder** — Change output directory via file picker
- 🌐 **Web UI** — Clean interface on `localhost:8899`

---

## 🚀 Quick Start

### 1. Install

```bash
git clone https://github.com/harozx/yt_downloader.git
cd yt_downloader
pip install -r requirements.txt
```

### 2. Install FFmpeg

| OS | Command |
|---|---|
| **Windows** | Download from [ffmpeg.org](https://ffmpeg.org/download.html), add to PATH |
| **macOS** | `brew install ffmpeg` |
| **Linux** | `sudo apt install ffmpeg` |

### 3. (Optional) Install aria2c

For faster downloads, place [`aria2c.exe`](https://github.com/aria2/aria2/releases) in the project root.  
Without it, yt-dlp's default downloader is used (still works, just slower).

### 4. Run

```bash
python app.py
```

Or on Windows, double-click `run.bat`.

Opens `http://localhost:8899` automatically. If already running, opens a new browser tab instead.

---

## 🎮 How It Works

```
Browser (Web UI)
    │
    ├── POST /api/download        → Start batch download job
    ├── POST /api/scan_playlist   → Preview playlist/channel videos
    ├── GET  /api/progress/:id    → SSE stream for real-time progress
    ├── POST /api/change_download_path → Pick output folder
    └── POST /api/shutdown        → Kill server
    │
Flask Server (app.py)
    │
    └── Downloader Engine (downloader.py)
            │
            ├── yt-dlp        → Video/audio extraction
            ├── aria2c        → Multi-connection acceleration
            └── FFmpeg        → Audio conversion (MP4 → MP3)
```

---

## 📁 Project Structure

```
yt_downloader/
├── app.py              # Flask server & REST API
├── downloader.py       # yt-dlp engine (download, playlist, convert)
├── utils.py            # URL validation
├── requirements.txt    # Dependencies: flask, yt-dlp, tqdm
├── run.bat             # Windows quick launcher
├── templates/
│   └── index.html      # Web UI template
├── static/
│   ├── css/style.css   # UI styles
│   └── js/app.js       # Frontend logic
└── downloads/          # Output folder (auto-created, gitignored)
```

## 🛠 Tech Stack

| Tool | Purpose |
|---|---|
| [**yt-dlp**](https://github.com/yt-dlp/yt-dlp) | YouTube download engine |
| [**Flask**](https://flask.palletsprojects.com/) | Web server & API |
| [**aria2c**](https://aria2.github.io/) | Multi-connection download accelerator |
| [**FFmpeg**](https://ffmpeg.org/) | Audio extraction & format conversion |
| [**tqdm**](https://tqdm.github.io/) | CLI progress bars |

---

## ⚠️ Disclaimer

This tool is for **personal use only**. Respect the terms of service of each platform and copyright laws.

## 📄 License

MIT License