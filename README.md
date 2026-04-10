# 🎬 YT Downloader

A web-based YouTube video & audio downloader with batch download support, multi-threaded acceleration, and a clean web UI.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-Web_UI-000000.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ Features

- 📥 Download videos from **YouTube** in best quality (MP4)
- 🎵 Extract **audio only** (MP3) from YouTube videos
- 📋 **Batch download** — paste multiple URLs at once
- 🔗 **Smart URL extraction** — paste messy share text, auto-extracts the URL
- ⚡ **Multi-threaded downloads** — aria2c integration for IDM-like speed
- 📊 Real-time progress tracking via SSE
- 📂 **Playlist & Channel support** — auto-expand and download all videos
- 🔄 **Skip duplicates** — detects already-downloaded videos
- 🌐 **Web UI** — runs on `localhost:8899`, no desktop app needed

---

## 🛠 Installation

### 1. Clone & install

```bash
git clone https://github.com/harozx/yt_downloader.git
cd yt_downloader
pip install -r requirements.txt
```

### 2. Install FFmpeg

**Windows:**
- Download from [ffmpeg.org](https://ffmpeg.org/download.html)
- Add `ffmpeg/bin` to your system PATH

**macOS:** `brew install ffmpeg`

**Linux:** `sudo apt install ffmpeg`

### 3. (Optional) Install aria2c for faster downloads

Download [aria2](https://github.com/aria2/aria2/releases) and place `aria2c.exe` in the project root.
Without aria2, downloads will use the default yt-dlp downloader.

---

## 🚀 Usage

```bash
python app.py
```

Opens `http://localhost:8899` in your browser automatically.

### Download Modes

| Mode | Description |
|---|---|
| **Video** | Best quality MP4 (configurable resolution) |
| **Audio** | MP3 at 192kbps |

### Batch Download

1. Paste URLs (one per line) in the input box
2. Choose video or audio format
3. Click **Download**

### Playlist / Channel

Paste a playlist or channel URL — the tool auto-expands and downloads all videos (skips Shorts and live streams).

---

## 📁 Project Structure

```
yt_downloader/
├── app.py              # Flask web server & API endpoints
├── downloader.py       # yt-dlp download engine
├── utils.py            # URL validation helpers
├── requirements.txt    # Python dependencies (flask, yt-dlp, tqdm)
├── run.bat             # Windows quick launcher
├── templates/          # HTML templates (Web UI)
├── static/             # CSS, JS assets
└── downloads/          # Downloaded files (auto-created, gitignored)
```

## 🔧 Tech Stack

- **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** — YouTube download engine
- **[Flask](https://flask.palletsprojects.com/)** — Web UI server
- **[aria2c](https://aria2.github.io/)** — Multi-connection download accelerator
- **[FFmpeg](https://ffmpeg.org/)** — Audio extraction & format conversion
- **[tqdm](https://tqdm.github.io/)** — CLI progress bars

---

## ⚠️ Disclaimer

This tool is for **personal use only**. Please respect the terms of service of each platform and copyright laws.

## 📄 License

MIT License