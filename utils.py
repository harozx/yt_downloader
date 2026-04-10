# utils.py
import re

# URL Patterns cho các nền tảng được hỗ trợ
URL_PATTERNS = {
    'youtube': r'(youtube\.com|youtu\.be)',
}

PLATFORM_NAMES = {
    'youtube': 'YouTube',
}

def validate_url(url, platform=None):
    """
    Kiểm tra URL có hợp lệ và thuộc platform nào.
    
    Args:
        url: URL cần kiểm tra
        platform: Nền tảng cụ thể ('youtube') hoặc None để detect tự động
        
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
            }
            return False, detected_platform, f"URL không phải là {expected.get(platform, platform)}"
    
    if detected_platform is None:
        return False, None, "Không nhận diện được nền tảng từ URL này"
    
    return True, detected_platform, None
