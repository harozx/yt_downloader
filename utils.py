# utils.py
import os
import re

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

def extract_url_from_text(text):
    """
    Trích xuất URL từ đoạn text chia sẻ (đặc biệt hữu ích cho Douyin/TikTok).
    
    Ví dụ input:
    "2.87 ufO:/ E@u.fO 06/30 年底了 把过去一年不好的都清空  https://v.douyin.com/noRBzybGLQA/ 复制此链接"
    
    Returns:
        str: URL được trích xuất, hoặc text gốc nếu không tìm thấy URL
    """
    # Pattern để match URLs
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    
    # Tìm tất cả URLs trong text
    urls = re.findall(url_pattern, text)
    
    if not urls:
        return text.strip()
    
    # Ưu tiên URLs của các platform được hỗ trợ
    for url in urls:
        for platform, pattern in URL_PATTERNS.items():
            if re.search(pattern, url, re.IGNORECASE):
                # Làm sạch URL (bỏ ký tự thừa ở cuối)
                url = url.rstrip('/')
                return url
    
    # Nếu không match platform nào, trả về URL đầu tiên
    return urls[0].rstrip('/')

def clear_screen():
    """Xóa màn hình console để giao diện sạch hơn."""
    os.system('cls' if os.name == 'nt' else 'clear')

def validate_url(url, platform=None):
    """
    Kiểm tra URL có hợp lệ và thuộc platform nào.
    
    Args:
        url: URL cần kiểm tra
        platform: Nền tảng cụ thể ('youtube', 'tiktok', 'douyin') hoặc None để detect tự động
        
    Returns:
        tuple: (is_valid: bool, detected_platform: str or None, error_message: str or None)
    """
    if not url or not url.startswith(('http://', 'https://')):
        return False, None, "URL không hợp lệ. Vui lòng nhập URL bắt đầu bằng http:// hoặc https://"
    
    # Detect platform từ URL
    detected_platform = None
    for name, pattern in URL_PATTERNS.items():
        if re.search(pattern, url, re.IGNORECASE):
            detected_platform = name
            break
    
    if platform:
        # Kiểm tra URL có khớp với platform mong muốn không
        if detected_platform != platform:
            expected = {
                'youtube': 'youtube.com hoặc youtu.be',
                'tiktok': 'tiktok.com',
                'douyin': 'douyin.com hoặc v.douyin.com'
            }
            return False, detected_platform, f"URL không phải là {expected.get(platform, platform)}"
    
    if detected_platform is None:
        return False, None, "Không nhận diện được nền tảng từ URL này"
    
    return True, detected_platform, None

def display_menu(title, options):
    """Hiển thị một menu được định dạng đẹp mắt."""
    print("=" * 50)
    print(f"| {title:^46} |")
    print("=" * 50)
    for i, option in enumerate(options, 1):
        print(f"| {i}. {option:<43} |")
    print("=" * 50)

def get_user_choice(prompt, max_choice):
    """Nhận và xác thực lựa chọn của người dùng."""
    while True:
        try:
            choice = int(input(prompt))
            if 1 <= choice <= max_choice:
                return choice
            else:
                print(f"Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến {max_choice}.")
        except ValueError:
            print("Vui lòng nhập một số.")

def get_url_with_validation(prompt, platform):
    """Nhận URL từ user và validate. Hỗ trợ paste text chia sẻ có nhiều nội dung thừa."""
    while True:
        raw_input = input(prompt).strip()
        # Tự động trích xuất URL từ text chia sẻ (Douyin/TikTok)
        url = extract_url_from_text(raw_input)
        
        if url != raw_input:
            print(f"   🔗 Đã trích xuất URL: {url}")
        
        is_valid, detected, error = validate_url(url, platform)
        if is_valid:
            return url
        print(f"❌ {error}")
        retry = input("Thử lại? (y/n): ").lower()
        if retry != 'y':
            return None

def get_multiple_urls(platform):
    """
    Nhận nhiều URLs từ user cho cùng một platform.
    
    Args:
        platform: Nền tảng ('youtube', 'tiktok', 'douyin')
        
    Returns:
        list: Danh sách các URL hợp lệ
    """
    platform_name = PLATFORM_NAMES.get(platform, platform)
    
    print(f"\n📋 Nhập nhiều URL {platform_name} (mỗi URL trên 1 dòng)")
    print("   💡 Có thể paste cả đoạn text chia sẻ - sẽ tự động trích xuất URL")
    print("   Nhấn Enter 2 lần liên tiếp hoặc nhập 'done' để hoàn tất")
    print("   Nhập 'cancel' để hủy")
    print("-" * 50)
    
    urls = []
    empty_count = 0
    
    while True:
        try:
            raw_input = input(f"URL #{len(urls) + 1}: ").strip()
        except EOFError:
            break
            
        # Kiểm tra điều kiện dừng
        if raw_input.lower() == 'done':
            break
        if raw_input.lower() == 'cancel':
            print("❌ Đã hủy nhập URLs")
            return []
        if not raw_input:
            empty_count += 1
            if empty_count >= 2:
                break
            continue
        
        empty_count = 0  # Reset counter
        
        # Tự động trích xuất URL từ text chia sẻ
        url = extract_url_from_text(raw_input)
        if url != raw_input:
            print(f"   🔗 Trích xuất: {url[:60]}..." if len(url) > 60 else f"   🔗 Trích xuất: {url}")
        
        # Validate URL
        is_valid, detected, error = validate_url(url, platform)
        if is_valid:
            urls.append(url)
            print(f"   ✅ Đã thêm URL #{len(urls)}")
        else:
            print(f"   ❌ {error} - Bỏ qua URL này")
    
    if urls:
        print(f"\n📊 Tổng cộng: {len(urls)} URL hợp lệ")
    else:
        print("\n⚠️ Không có URL nào được nhập")
    
    return urls

def ask_single_or_batch():
    """Hỏi user muốn tải 1 URL hay nhiều URLs."""
    options = ["Tải 1 URL", "Tải nhiều URLs cùng lúc"]
    display_menu("Chọn chế độ tải", options)
    return get_user_choice("Lựa chọn của bạn: ", 2)