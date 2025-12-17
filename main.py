# main.py
from downloader import Downloader
from utils import (
    clear_screen, display_menu, get_user_choice, 
    get_url_with_validation, get_multiple_urls, ask_single_or_batch
)

def handle_youtube_download(downloader):
    """Xử lý logic tải một hoặc nhiều video/audio từ YouTube."""
    mode = ask_single_or_batch()
    
    if mode == 1:
        # Tải 1 URL
        url = get_url_with_validation("Vui lòng nhập URL của video YouTube: ", 'youtube')
        if not url:
            return
        urls = [url]
    else:
        # Tải nhiều URLs
        urls = get_multiple_urls('youtube')
        if not urls:
            return
    
    main_options = ["Tải Video (Chất lượng tốt nhất)", "Chỉ tải Âm thanh (MP3)"]
    display_menu("Chọn loại tải xuống", main_options)
    choice = get_user_choice("Lựa chọn của bạn: ", len(main_options))

    print(f"\n🚀 Bắt đầu tải {len(urls)} URL(s)...\n")
    
    for i, url in enumerate(urls, 1):
        print(f"\n{'='*50}")
        print(f"📥 Đang tải [{i}/{len(urls)}]: {url[:60]}...")
        print(f"{'='*50}")
        
        if choice == 1:
            downloader.download_video(url)
        elif choice == 2:
            downloader.download_audio(url)
    
    print(f"\n✅ Hoàn thành tải {len(urls)} URL(s)!")

def handle_tiktok_download(downloader):
    """Xử lý logic tải một hoặc nhiều video TikTok."""
    mode = ask_single_or_batch()
    
    if mode == 1:
        url = get_url_with_validation("Vui lòng nhập URL của video TikTok: ", 'tiktok')
        if not url:
            return
        urls = [url]
    else:
        urls = get_multiple_urls('tiktok')
        if not urls:
            return
    
    print(f"\n🚀 Bắt đầu tải {len(urls)} video TikTok...\n")
    
    for i, url in enumerate(urls, 1):
        print(f"\n{'='*50}")
        print(f"📥 Đang tải [{i}/{len(urls)}]: {url[:60]}...")
        print(f"{'='*50}")
        downloader.download_tiktok(url)
    
    print(f"\n✅ Hoàn thành tải {len(urls)} video TikTok!")

def handle_douyin_download(downloader):
    """Xử lý logic tải một hoặc nhiều video Douyin (抖音)."""
    print("\n📌 Định dạng URL Douyin được hỗ trợ:")
    print("   • https://v.douyin.com/xxxxxx/")
    print("   • https://www.douyin.com/video/xxxxxxxxxxx")
    print("   ⚠️  Link /discover?modal_id=... KHÔNG được hỗ trợ\n")
    
    mode = ask_single_or_batch()
    
    if mode == 1:
        url = get_url_with_validation("Vui lòng nhập URL của video Douyin: ", 'douyin')
        if not url:
            return
        urls = [url]
    else:
        urls = get_multiple_urls('douyin')
        if not urls:
            return
    
    print(f"\n🚀 Bắt đầu tải {len(urls)} video Douyin...\n")
    
    for i, url in enumerate(urls, 1):
        print(f"\n{'='*50}")
        print(f"📥 Đang tải [{i}/{len(urls)}]: {url[:60]}...")
        print(f"{'='*50}")
        downloader.download_douyin(url)
    
    print(f"\n✅ Hoàn thành tải {len(urls)} video Douyin!")

def handle_playlist_download(downloader):
    """Xử lý logic tải một hoặc nhiều playlist YouTube."""
    mode = ask_single_or_batch()
    
    if mode == 1:
        url = get_url_with_validation("Vui lòng nhập URL của playlist YouTube: ", 'youtube')
        if not url:
            return
        urls = [url]
    else:
        print("\n💡 Mẹo: Bạn có thể nhập nhiều playlist URLs")
        urls = get_multiple_urls('youtube')
        if not urls:
            return
    
    print(f"\n🚀 Bắt đầu tải {len(urls)} playlist(s)...\n")
    
    for i, url in enumerate(urls, 1):
        print(f"\n{'='*50}")
        print(f"📥 Đang tải playlist [{i}/{len(urls)}]")
        print(f"{'='*50}")
        downloader.download_playlist(url)
    
    print(f"\n✅ Hoàn thành tải {len(urls)} playlist(s)!")

def main():
    """Hàm chính chạy vòng lặp ứng dụng."""
    downloader = Downloader()
    while True:
        clear_screen()
        print("*" * 55)
        print("*   YOUTUBE, TIKTOK & DOUYIN DOWNLOADER               *")
        print("*   (Sử dụng engine yt-dlp - Hỗ trợ batch download)   *")
        print("*" * 55)
        
        options = [
            "Tải video YouTube (đơn/nhiều)",
            "Tải video TikTok (đơn/nhiều)", 
            "Tải video Douyin (đơn/nhiều)",
            "Tải Playlist YouTube (đơn/nhiều)",
            "Thoát"
        ]
        display_menu("MENU CHÍNH", options)
        
        choice = get_user_choice("Nhập lựa chọn của bạn: ", len(options))

        if choice == 1:
            handle_youtube_download(downloader)
        elif choice == 2:
            handle_tiktok_download(downloader)
        elif choice == 3:
            handle_douyin_download(downloader)
        elif choice == 4:
            handle_playlist_download(downloader)
        elif choice == 5:
            print("Cảm ơn đã sử dụng chương trình. Tạm biệt!")
            break
        
        input("\nNhấn Enter để tiếp tục...")

if __name__ == "__main__":
    main()