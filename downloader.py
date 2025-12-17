# downloader.py
"""
Downloader Module với Playwright Fallback cho Douyin
Tải video từ TikTok, Douyin, YouTube và các nền tảng khác

Features:
- yt-dlp integration với progress bar
- Playwright fallback cho Douyin khi cần cookies
- Auto file naming với timestamp
"""

import os
import re
import logging
from datetime import datetime
from typing import Optional, Tuple
from tqdm import tqdm
import yt_dlp

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


# URL Patterns cho các nền tảng được hỗ trợ
URL_PATTERNS = {
    'youtube': r'(youtube\.com|youtu\.be)',
    'tiktok': r'(tiktok\.com|vm\.tiktok\.com)',
    'douyin': r'(douyin\.com|v\.douyin\.com)',
}

PLATFORM_NAMES = {
    'youtube': 'YouTube',
    'tiktok': 'TikTok',
    'douyin': 'Douyin (抖音)'
}


def extract_url_from_text(text: str) -> str:
    """Trích xuất URL từ đoạn text chia sẻ."""
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    urls = re.findall(url_pattern, text)
    
    if not urls:
        return text.strip()
    
    for url in urls:
        for platform, pattern in URL_PATTERNS.items():
            if re.search(pattern, url, re.IGNORECASE):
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
    """Tải video từ các nền tảng sử dụng yt-dlp với Playwright fallback."""
    
    def __init__(self, download_path: str = "downloads"):
        self.download_path = download_path
        if not os.path.exists(self.download_path):
            os.makedirs(self.download_path)
    
    def detect_platform(self, url: str) -> Optional[str]:
        """Detect platform từ URL."""
        for platform, pattern in URL_PATTERNS.items():
            if re.search(pattern, url, re.IGNORECASE):
                return platform
        return None
    
    def _extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID từ URL."""
        # TikTok / Douyin
        video_match = re.search(r'/video/(\d+)', url)
        if video_match:
            return video_match.group(1)[:12]
        
        # YouTube
        youtube_match = re.search(r'(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})', url)
        if youtube_match:
            return youtube_match.group(1)
        
        return None
    
    def _generate_filename(self, url: str, platform: Optional[str] = None) -> str:
        """Tạo tên file unique với timestamp."""
        platform = platform or self.detect_platform(url) or "video"
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        video_id = self._extract_video_id(url)
        
        if video_id:
            return f"{platform}_{video_id}_{timestamp}"
        return f"{platform}_{timestamp}"
    
    def _download_with_options(self, url: str, options: dict, platform_name: str) -> bool:
        """Generic download method với yt-dlp."""
        progress_hook = TqdmProgressHook()
        options['progress_hooks'] = [progress_hook]
        
        try:
            logger.info(f"Bắt đầu tải từ {platform_name}...")
            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([url])
            return True
        except yt_dlp.utils.DownloadError as e:
            error_msg = str(e).lower()
            logger.error(f"❌ Lỗi yt-dlp: {e}")
            
            # Trả về error message để caller có thể xử lý
            raise e
        except Exception as e:
            logger.error(f"❌ Lỗi không xác định: {e}")
            raise e
    
    def download_video(self, url: str) -> bool:
        """Tải video chất lượng cao nhất."""
        options = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
            'merge_output_format': 'mp4',
        }
        return self._download_with_options(url, options, "YouTube Video")

    def download_audio(self, url: str) -> bool:
        """Chỉ tải âm thanh (MP3)."""
        options = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        }
        logger.info("Đang tải và chuyển đổi sang MP3...")
        return self._download_with_options(url, options, "YouTube Audio")

    def download_playlist(self, url: str) -> bool:
        """Tải toàn bộ playlist."""
        playlist_folder = os.path.join(
            self.download_path, 
            '%(playlist_title)s', 
            '%(playlist_index)s - %(title)s.%(ext)s'
        )
        options = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': playlist_folder,
            'merge_output_format': 'mp4',
            'ignoreerrors': True,
            'playliststart': 1,
        }
        logger.info("Bắt đầu tải playlist...")
        return self._download_with_options(url, options, "YouTube Playlist")

    def download_tiktok(self, url: str) -> bool:
        """Tải video TikTok."""
        tiktok_path = os.path.join(self.download_path, 'tiktoks')
        if not os.path.exists(tiktok_path):
            os.makedirs(tiktok_path)
        
        options = {
            'outtmpl': os.path.join(tiktok_path, '%(title)s - %(uploader)s.%(ext)s'),
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            },
        }
        logger.info("Đang lấy thông tin video TikTok...")
        return self._download_with_options(url, options, "TikTok")

    def download_douyin(self, url: str) -> bool:
        """
        Tải video Douyin bằng Playwright.
        
        ⚠️ Douyin LUÔN yêu cầu cookies, nên yt-dlp không hoạt động.
        Chúng ta dùng Playwright để:
        1. Mở trang video trong browser
        2. Bắt video URL từ network requests  
        3. Download trực tiếp video
        """
        douyin_path = os.path.join(self.download_path, 'douyin')
        if not os.path.exists(douyin_path):
            os.makedirs(douyin_path)
        
        # Tạo tên file với timestamp
        filename = self._generate_filename(url, "douyin")
        output_path = os.path.join(douyin_path, f"{filename}.mp4")
        
        logger.info("🎭 Douyin yêu cầu cookies - Sử dụng Playwright...")
        return self._download_douyin_playwright(url, output_path)

    def _download_douyin_playwright(self, url: str, output_path: str) -> bool:
        """
        Tải Douyin bằng Playwright (bypass yt-dlp khi bị chặn).
        
        Playwright sẽ:
        1. Mở trang video trong browser headless
        2. Bắt video URL từ network requests
        3. Download trực tiếp video file
        """
        logger.info("🎭 Đang tải Douyin bằng Playwright...")
        
        try:
            from playwright.sync_api import sync_playwright
            import requests
        except ImportError:
            logger.error("❌ Cần cài đặt: pip install playwright requests")
            logger.error("   Sau đó chạy: playwright install chromium")
            return False
        
        try:
            # Bước 1: Resolve short URL để lấy video ID
            headers = {
                'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15',
            }
            
            logger.info("Đang resolve URL...")
            resp = requests.head(url, headers=headers, allow_redirects=True, timeout=10)
            final_url = resp.url
            
            # Extract video ID
            video_id_match = re.search(r'/video/(\d+)', final_url)
            if not video_id_match:
                video_id_match = re.search(r'modal_id=(\d+)', final_url)
            
            if not video_id_match:
                logger.error("❌ Không tìm thấy Video ID từ URL")
                return False
            
            video_id = video_id_match.group(1)
            video_url = f"https://www.douyin.com/video/{video_id}"
            logger.info(f"Video ID: {video_id}")
            
            # Bước 2: Mở browser và bắt video URL
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=True,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1',
                    viewport={'width': 390, 'height': 844},
                    is_mobile=True,
                )
                
                page = context.new_page()
                
                # Bắt video URLs từ network
                video_urls = []
                
                def handle_response(response):
                    url = response.url
                    cdn_patterns = [
                        'douyinvod.com',
                        'bytedance.com', 
                        'pstatp.com',
                        'bytecdn.cn',
                        'douyincdn.com',
                        '.mp4',
                        'mime_type=video',
                        'video/mp4',
                    ]
                    for pattern in cdn_patterns:
                        if pattern in url and 'poster' not in url and 'cover' not in url:
                            video_urls.append(url)
                            break
                
                page.on("response", handle_response)
                
                logger.info("Đang mở trang video...")
                page.goto(video_url, wait_until="domcontentloaded", timeout=30000)
                
                # Đợi video load
                logger.info("Đợi video load...")
                page.wait_for_timeout(8000)
                
                # Thử lấy video src từ DOM
                video_src = None
                try:
                    video_element = page.query_selector('video')
                    if video_element:
                        video_src = video_element.get_attribute('src')
                        if video_src:
                            logger.info(f"Lấy từ DOM: {video_src[:60]}...")
                except Exception as e:
                    logger.warning(f"DOM extraction: {e}")
                
                # Nếu không có từ DOM, dùng từ network
                if not video_src and video_urls:
                    for vurl in video_urls:
                        if '.mp4' in vurl or 'douyinvod' in vurl:
                            video_src = vurl
                            break
                    if not video_src:
                        video_src = video_urls[0]
                
                browser.close()
                
                if not video_src:
                    logger.error("❌ Không tìm thấy video URL trong trang")
                    return False
                
                # Fix relative URL
                if video_src.startswith('/'):
                    video_src = f"https://www.douyin.com{video_src}"
                
                # Bước 3: Download video trực tiếp
                logger.info("📥 Đang tải video...")
                
                video_headers = {
                    'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X)',
                    'Referer': 'https://www.douyin.com/',
                }
                
                video_resp = requests.get(video_src, headers=video_headers, stream=True, timeout=60)
                
                if video_resp.status_code == 200:
                    total_size = int(video_resp.headers.get('content-length', 0))
                    
                    with open(output_path, 'wb') as f:
                        with tqdm(total=total_size, unit='B', unit_scale=True, desc="Downloading") as pbar:
                            for chunk in video_resp.iter_content(chunk_size=8192):
                                f.write(chunk)
                                pbar.update(len(chunk))
                    
                    logger.info(f"✅ Đã lưu: {output_path}")
                    return True
                else:
                    logger.error(f"❌ HTTP Error: {video_resp.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Playwright download thất bại: {e}")
            print("\n💡 Gợi ý khắc phục:")
            print("   1. Cài Playwright: pip install playwright")
            print("   2. Cài browser: playwright install chromium")
            print("   3. Thử video khác hoặc dùng TikTok thay Douyin")
            return False


# Test CLI
if __name__ == "__main__":
    print("=" * 50)
    print("Video Downloader - Test Mode")
    print("=" * 50)
    
    downloader = Downloader()
    
    test_url = input("\nNhập URL (hoặc paste đoạn text chia sẻ): ").strip()
    
    if test_url:
        clean_url = extract_url_from_text(test_url)
        if clean_url != test_url:
            print(f"🔗 Đã trích xuất: {clean_url}")
        
        platform = downloader.detect_platform(clean_url)
        print(f"📱 Platform: {PLATFORM_NAMES.get(platform, 'Unknown')}")
        
        if platform == 'douyin':
            downloader.download_douyin(clean_url)
        elif platform == 'tiktok':
            downloader.download_tiktok(clean_url)
        elif platform == 'youtube':
            downloader.download_video(clean_url)
        else:
            print("❌ Platform không được hỗ trợ")