# downloader.py
"""
Downloader Module — Tải video từ YouTube

Features:
- yt-dlp cho YouTube
- Auto file naming với rút gọn URL
- Progress bar (tqdm)
"""

import os
import re
import logging
from datetime import datetime
from typing import Optional
from tqdm import tqdm
import yt_dlp

logger = logging.getLogger(__name__)

# URL Patterns cho YouTube
URL_PATTERNS = {
    'youtube': r'(youtube\.com|youtu\.be)',
}

PLATFORM_NAMES = {
    'youtube': 'YouTube',
}

def extract_url_from_text(text: str) -> str:
    """Trích xuất URL từ đoạn text chia sẻ."""
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    urls = re.findall(url_pattern, text)
    
    if not urls:
        return text.strip()
    
    for url in urls:
        if re.search(URL_PATTERNS['youtube'], url, re.IGNORECASE):
            return url.rstrip('/')
    
    return urls[0].rstrip('/')


class TqdmProgressHook:
    """Progress hook cho yt-dlp với tqdm."""
    
    def __init__(self):
        self.pbar = None

    def __call__(self, d):
        if d['status'] == 'downloading':
            if self.pbar is None:
                total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                self.pbar = tqdm(
                    total=total if total else None,
                    unit='B',
                    unit_scale=True,
                    desc=d.get('filename', 'Downloading')[:50]
                )
            downloaded = d.get('downloaded_bytes', 0)
            update_bytes = downloaded - self.pbar.n
            if update_bytes > 0:
                self.pbar.update(update_bytes)
        elif d['status'] == 'finished':
            if self.pbar:
                self.pbar.close()
                self.pbar = None
            logger.info(f"✅ Tải xong: {d.get('filename', 'unknown')}")


class Downloader:
    """Tải video từ YouTube."""
    
    def __init__(self, download_path: str = "downloads"):
        self.download_path = download_path
        os.makedirs(self.download_path, exist_ok=True)
        self.skip_downloaded = True
    
    # ─── Shared helpers ────────────────────────────────────────────────
    
    def _extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID từ URL."""
        youtube_match = re.search(r'(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})', url)
        if youtube_match:
            return youtube_match.group(1)
        
        return None
    
    def _generate_filename(self, url: str) -> str:
        """Tạo tên file unique với timestamp."""
        platform = "youtube"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        video_id = self._extract_video_id(url)
        
        if video_id:
            return f"{platform}_{video_id}_{timestamp}"
        return f"{platform}_{timestamp}"
    
    def _create_skip_filter(self, base_path: str):
        def match_filter(info: dict) -> Optional[str]:
            title = info.get('title', '')
            if not title: return None
            playlist_title = info.get('playlist_title')
            check_path = base_path
            if playlist_title:
                check_path = os.path.join(base_path, playlist_title)
            if not os.path.exists(check_path):
                return None
            safe_title = re.sub(r'[\\/*?:"<>|]', "", title).lower()
            if not safe_title: return None
            for f in os.listdir(check_path):
                f_path = os.path.join(check_path, f)
                if os.path.isfile(f_path):
                    f_name = os.path.splitext(f)[0].lower()
                    if safe_title in f_name or f_name in safe_title:
                        return "Đã có trên máy (Bỏ qua)"
            return None
        return match_filter

    def _download_with_ytdlp(self, url: str, options: dict, platform_name: str) -> bool:
        """Download bằng yt-dlp."""
        progress_hook = TqdmProgressHook()
        options['progress_hooks'] = [progress_hook]
        
        try:
            logger.info(f"📥 Bắt đầu tải từ {platform_name}...")
            with yt_dlp.YoutubeDL(options) as ydl:
                result = ydl.download([url])
            return result == 0
        except yt_dlp.utils.DownloadError as e:
            logger.error(f"❌ Lỗi yt-dlp: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Lỗi: {e}")
            return False
    
    # ─── YouTube ───────────────────────────────────────────────────────
    
    def download_video(self, url: str, max_quality: str = 'best', max_videos: int = 0) -> bool:
        """Tải video YouTube chất lượng mong muốn."""
        video_path = self.download_path
        os.makedirs(video_path, exist_ok=True)
        
        if max_quality and max_quality != 'best':
            fmt = f'bestvideo[height<=?{max_quality}][ext=mp4]+bestaudio[ext=m4a]/best[height<=?{max_quality}][ext=mp4]/best'
        else:
            fmt = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
            
        options = {
            'format': fmt,
            'outtmpl': os.path.join(video_path, '%(title)s.%(ext)s'),
            'merge_output_format': 'mp4',
            'concurrent_fragment_downloads': 5, # IDM style: chia 5 phần tải cùng lúc cho MPD
            'external_downloader': os.path.join(os.path.dirname(__file__), 'aria2c.exe'), # The core of IDM-like logic: aria2c for HTTP streams
            'external_downloader_args': ['-c', '-j', '5', '-x', '5', '-s', '5', '-k', '1M'], # 5 connections per file
        }
        
        if max_videos > 0:
            options['max_downloads'] = max_videos

        if self.skip_downloaded:
            options['nooverwrites'] = True
            options['match_filter'] = self._create_skip_filter(self.download_path)
            
        return self._download_with_ytdlp(url, options, "YouTube Video")

    def extract_playlist_videos(self, url: str, max_videos: int = 0) -> list:
        """Lấy danh sách các URL video và title từ playlist hoặc channel."""
        options = {
            'extract_flat': True,
            'quiet': True,
        }
        
        if max_videos > 0:
            options['playlistend'] = max_videos
        logger.info(f"🔍 Đang trích xuất danh sách video từ: {url}")
        try:
            with yt_dlp.YoutubeDL(options) as ydl:
                info = ydl.extract_info(url, download=False)
                if 'entries' in info:
                    results = []
                    for entry in info['entries']:
                        if entry:
                            v_url = entry.get('url') or entry.get('webpage_url')
                            if not v_url:
                                continue
                                
                            # Lọc bỏ YouTube Shorts
                            if '/shorts/' in v_url:
                                continue
                                
                            # Lọc bỏ Live Streams (đang live hoặc là luồng trực tiếp)
                            if entry.get('is_live') is True or entry.get('live_status') == 'is_live' or 'live' in entry.get('title', '').lower() and 'stream' in entry.get('title', '').lower():
                                continue
                                
                            results.append({
                                'url': v_url,
                                'title': entry.get('title', 'Unknown Title'),
                                'id': entry.get('id', '')
                            })
                    return results
                else:
                    return [{'url': url, 'title': info.get('title', 'Unknown Title'), 'id': info.get('id', '')}]
        except Exception as e:
            logger.error(f"❌ Lỗi khi trích xuất playlist: {e}")
            return [{'url': url, 'title': 'Unknown Title', 'id': ''}]

    def download_audio(self, url: str) -> bool:
        """Tải audio YouTube (MP3)."""
        audio_path = self.download_path
        os.makedirs(audio_path, exist_ok=True)
        
        options = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(audio_path, '%(title)s.%(ext)s'),
            'concurrent_fragment_downloads': 5,
            'external_downloader': os.path.join(os.path.dirname(__file__), 'aria2c.exe'),
            'external_downloader_args': ['-c', '-j', '5', '-x', '5', '-s', '5', '-k', '1M'],
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        }
        
        if self.skip_downloaded:
            options['nooverwrites'] = True
            options['match_filter'] = self._create_skip_filter(self.download_path)
            
        return self._download_with_ytdlp(url, options, "YouTube Audio")

    def download_playlist(self, url: str, max_quality: str = 'best') -> bool:
        """Tải toàn bộ playlist YouTube."""
        # Vẫn tạo folder riêng cho playlist để không bị lộn xộn, nhưng nằm thẳng ở thư mục tải
        playlist_folder = os.path.join(
            self.download_path,
            '%(playlist_title)s',
            '%(playlist_index)s - %(title)s.%(ext)s'
        )
        if max_quality and max_quality != 'best':
            fmt = f'bestvideo[height<=?{max_quality}][ext=mp4]+bestaudio[ext=m4a]/best[height<=?{max_quality}][ext=mp4]/best'
        else:
            fmt = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
        
        options = {
            'format': fmt,
            'outtmpl': playlist_folder,
            'merge_output_format': 'mp4',
            'ignoreerrors': True,
            'playliststart': 1,
            'concurrent_fragment_downloads': 5,
        }
        
        if self.skip_downloaded:
            options['nooverwrites'] = True
            options['match_filter'] = self._create_skip_filter(self.download_path)
            
        return self._download_with_ytdlp(url, options, "YouTube Playlist")

    # ─── MP4 → MP3 ────────────────────────────────────────────────────
    
    def convert_mp4_to_mp3(self, input_path: str, output_path: Optional[str] = None) -> str:
        """Chuyển đổi MP4 → MP3 bằng FFmpeg."""
        import subprocess
        import shutil
        
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"File không tồn tại: {input_path}")
        
        ffmpeg_path = shutil.which("ffmpeg")
        if not ffmpeg_path:
            for path in [
                os.path.join(os.path.dirname(__file__), "ffmpeg", "ffmpeg.exe"),
                os.path.join(os.path.dirname(__file__), "ffmpeg.exe"),
            ]:
                if os.path.exists(path):
                    ffmpeg_path = path
                    break
        
        if not ffmpeg_path:
            raise RuntimeError("FFmpeg không được cài đặt! Tải từ: https://ffmpeg.org/download.html")
        
        if output_path is None:
            output_path = os.path.splitext(input_path)[0] + ".mp3"
        
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        
        logger.info(f"🎵 Đang chuyển đổi sang MP3...")
        
        cmd = [
            ffmpeg_path, "-i", input_path,
            "-vn", "-acodec", "libmp3lame",
            "-ab", "192k", "-ar", "44100",
            "-y", output_path
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode != 0:
                raise RuntimeError(f"FFmpeg thất bại: {result.stderr[:200]}")
            
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path) / (1024 * 1024)
                logger.info(f"✅ Đã tạo MP3: {output_path} ({file_size:.1f} MB)")
                return output_path
            else:
                raise RuntimeError("FFmpeg hoàn thành nhưng không tạo được file")
                
        except subprocess.TimeoutExpired:
            raise RuntimeError("FFmpeg timeout sau 5 phút")


# ─── CLI Test ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )
    
    print("=" * 50)
    print("Video Downloader - Test Mode")
    print("=" * 50)
    
    downloader = Downloader()
    test_url = input("\nNhập URL (hoặc paste đoạn text chia sẻ): ").strip()
    
    if test_url:
        clean_url = extract_url_from_text(test_url)
        if clean_url != test_url:
            print(f"🔗 Đã trích xuất: {clean_url}")
        
        platform = "youtube"
        if downloader.download_video(clean_url):
            print("✅ Xong!")
        else:
            print("❌ Tải thất bại")




