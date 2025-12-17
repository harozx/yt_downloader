# 🎬 YT Downloader

A powerful CLI tool to download videos from **YouTube**, **TikTok**, and **Douyin (抖音)** with batch download support.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows%20|%20Linux%20|%20macOS-lightgrey.svg)

## ✨ Features

- 📥 Download videos from **YouTube**, **TikTok**, and **Douyin**
- 🎵 Extract audio only (MP3) from YouTube videos
- 📋 **Batch download** - Download multiple URLs at once
- 🔗 **Smart URL extraction** - Paste messy share text, auto-extract URL
- 🎭 **Playwright fallback** for Douyin (bypasses cookie restrictions)
- 📊 Progress bar with real-time download status
- ✅ URL validation for each platform

## 📋 Requirements

- **Python 3.8+**
- **FFmpeg** - Required for merging video/audio and MP3 conversion

## 🛠️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/yt_downloader.git
cd yt_downloader
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Install Playwright (for Douyin support)

```bash
pip install playwright requests
playwright install chromium
```

### 4. Install FFmpeg

**Windows:**
- Download from [ffmpeg.org](https://ffmpeg.org/download.html)
- Add `ffmpeg/bin` to your system PATH

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update && sudo apt install ffmpeg
```

## 🚀 Usage

### Run the application

```bash
python main.py
```

### Menu Options

```
==================================================
|                   MENU CHÍNH                   |
==================================================
| 1. Tải video YouTube (đơn/nhiều)               |
| 2. Tải video TikTok (đơn/nhiều)                |
| 3. Tải video Douyin (đơn/nhiều)                |
| 4. Tải Playlist YouTube (đơn/nhiều)            |
| 5. Thoát                                       |
==================================================
```

### Batch Download

1. Select a platform
2. Choose "Tải nhiều URLs cùng lúc"
3. Paste URLs (one per line)
4. Press Enter twice or type `done` to start

### Smart URL Extraction

You can paste messy share text from Douyin/TikTok:

```
2.87 ufO:/ 年底了 https://v.douyin.com/noRBzybGLQA/ 复制此链接...
```

The tool will automatically extract: `https://v.douyin.com/noRBzybGLQA`

## 📁 Project Structure

```
yt_downloader/
├── main.py           # Entry point - CLI menu
├── downloader.py     # Download logic with yt-dlp & Playwright
├── utils.py          # URL validation, helpers
├── requirements.txt  # Python dependencies
├── downloads/        # Downloaded videos (auto-created)
│   ├── tiktoks/
│   └── douyin/
└── README.md
```

## 🔧 How It Works

| Platform | Method |
|----------|--------|
| YouTube | yt-dlp (best quality) |
| TikTok | yt-dlp |
| Douyin | 🎭 Playwright (captures video from network) |

### Why Playwright for Douyin?

Douyin requires cookies/login for video access. This tool uses Playwright to:
1. Open the video page in a headless browser
2. Capture the video URL from network requests
3. Download the video directly

## 📦 Build Executable (Optional)

```bash
pip install pyinstaller
pyinstaller --onefile --console --name "YT_Downloader" main.py
```

The executable will be in the `dist/` folder.

## ⚠️ Disclaimer

This tool is for personal use only. Please respect the terms of service of each platform and copyright laws.

## 📄 License

MIT License - See [LICENSE](LICENSE) for details.

## 🤝 Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

---

Made with ❤️ by [Your Name]