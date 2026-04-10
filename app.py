"""
Flask Web Server cho YouTube Downloader
Chạy trên localhost:8899
"""

import os
import uuid
import json
import threading
from flask import Flask, render_template, request, jsonify, Response, send_from_directory
from downloader import Downloader, extract_url_from_text
from utils import validate_url

app = Flask(__name__)
downloader = Downloader()

# Store download progress
download_tasks = {}

@app.route('/')
def index():
    """Trang chủ"""
    return render_template('index.html', default_path=os.path.abspath(downloader.download_path))

@app.route('/api/download', methods=['POST'])
def start_download():
    """Bắt đầu tải video/audio"""
    data = request.json
    urls_text = data.get('urls', '')
    format_type = data.get('format', 'video')  # 'video' or 'audio'
    max_threads = int(data.get('threads', 8))
    max_videos = int(data.get('maxVideos', 0))
    max_quality = data.get('quality', 'best')
    skip_downloaded = data.get('skipDownloaded', True)
    
    # Parse URLs (mỗi dòng 1 URL)
    raw_urls = [line.strip() for line in urls_text.split('\n') if line.strip()]
    
    # Extract và validate URLs
    valid_urls = []
    errors = []
    
    for raw_url in raw_urls:
        url = extract_url_from_text(raw_url)
        is_valid, detected, error = validate_url(url)
        
        # Tự động thêm /videos cho link channel dạng @channel_name nếu chưa có
        if is_valid and '/@' in url and not url.endswith(('/videos', '/shorts', '/streams', '/live')):
            url = url.rstrip('/') + '/videos'
            
        if is_valid:
            valid_urls.append(url)
        else:
            errors.append({'url': raw_url[:50], 'error': error})
    
    if not valid_urls:
        return jsonify({'success': False, 'error': 'Không có URL hợp lệ', 'errors': errors})
    
    # Tạo task ID
    task_id = str(uuid.uuid4())[:8]
    download_tasks[task_id] = {
        'status': 'pending',
        'total': len(valid_urls),
        'completed': 0,
        'current': '',
        'results': [],
        'errors': errors
    }
    
    # Chạy download trong background thread
    def run_downloads():
        task = download_tasks[task_id]
        task['status'] = 'downloading'
        
        # 1. Expand playlists/channels
        expanded_urls = []
        for index, url in enumerate(valid_urls):
            task['progress_text'] = f'Đang phân tích URL {index+1}/{len(valid_urls)}'
            if any(kw in url.lower() for kw in ['playlist', '/c/', '/channel/', '/user/', '@', '/videos']):
                extracted = downloader.extract_playlist_videos(url, max_videos=max_videos)
                for item in extracted:
                    expanded_urls.append(item['url'] if isinstance(item, dict) else item)
            else:
                expanded_urls.append(url)
                
        # Update total tasks after expansion
        task['total'] = len(expanded_urls)
        task['completed'] = 0
        
        import concurrent.futures
        from threading import Lock
        
        progress_lock = Lock()
        
        def download_single(url):
            try:
                with progress_lock:
                    task['current'] = url[:60] + '...' if len(url) > 60 else url
                    
                if format_type == 'audio':
                    success = downloader.download_audio(url)
                else:
                    success = downloader.download_video(url, max_quality=max_quality, max_videos=max_videos)
                
                with progress_lock:
                    if success:
                        task['results'].append({'url': url, 'status': 'success'})
                    else:
                        task['results'].append({'url': url, 'status': 'failed'})
            except Exception as e:
                with progress_lock:
                    task['results'].append({'url': url, 'status': 'error', 'message': str(e)[:100]})
            finally:
                with progress_lock:
                    task['completed'] += 1
                    task['progress_text'] = f'Đang tải {task["completed"]}/{task["total"]} (Luồng: {max_threads})'

        # 2. Download concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_threads) as executor:
            executor.map(download_single, expanded_urls)
        
        task['status'] = 'completed'
        task['current'] = ''
        task['progress_text'] = f'Hoàn thành {task["completed"]}/{task["total"]}'
    
    thread = threading.Thread(target=run_downloads)
    thread.start()
    
    return jsonify({
        'success': True, 
        'task_id': task_id, 
        'total': len(valid_urls),
        'errors': errors
    })

@app.route('/api/scan_playlist', methods=['POST'])
def scan_playlist():
    """Quét playlist/channel và trả về danh sách video (không tải)."""
    data = request.json
    url_text = data.get('url', '').strip()
    
    if not url_text:
        return jsonify({'success': False, 'error': 'Vui lòng nhập URL hợp lệ'})
        
    url = extract_url_from_text(url_text)
    is_valid, detected, error = validate_url(url)
    
    # Tự động thêm /videos cho link channel dạng @channel_name nếu chưa có
    if is_valid and '/@' in url and not url.endswith(('/videos', '/shorts', '/streams', '/live')):
        url = url.rstrip('/') + '/videos'
        
    if not is_valid:
        return jsonify({'success': False, 'error': error})
        
    try:
        # Extract videos
        videos = downloader.extract_playlist_videos(url)
        
        # Check which ones are already downloaded
        download_path = downloader.download_path
        existing_files = set()
        for root, dirs, filenames in os.walk(download_path):
            for filename in filenames:
                existing_files.add(filename)
                
        # Simple heuristic: if the video ID is in the filename, it's probably downloaded
        for video in videos:
            vid = video.get('id', '')
            video['downloaded'] = False
            if vid:
                for f in existing_files:
                    if vid in f:
                        video['downloaded'] = True
                        break
                        
        return jsonify({'success': True, 'videos': videos})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/progress/<task_id>')
def get_progress(task_id):
    """Stream tiến trình download (SSE)"""
    def generate():
        while True:
            if task_id not in download_tasks:
                yield f"data: {json.dumps({'error': 'Task not found'})}\n\n"
                break
            
            task = download_tasks[task_id]
            yield f"data: {json.dumps(task)}\n\n"
            
            if task['status'] == 'completed':
                break
            
            import time
            time.sleep(0.5)
    
    return Response(generate(), mimetype='text/event-stream')

@app.route('/api/change_download_path', methods=['POST'])
def change_download_path():
    """Mở hộp thoại chọn thư mục và cập nhật đường dẫn tải xuống"""
    try:
        import tkinter as tk
        from tkinter import filedialog
        
        # Ẩn cửa sổ chính của tkinter
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True) # Đảm bảo hiện lên trên cùng
        
        # Mở hộp thoại chọn thư mục
        selected_dir = filedialog.askdirectory(
            initialdir=downloader.download_path,
            title="Chọn thư mục tải xuống"
        )
        
        root.destroy()
        
        if selected_dir:
            # Normalize path
            selected_dir = os.path.normpath(selected_dir)
            downloader.download_path = selected_dir
            return jsonify({'success': True, 'path': selected_dir})
        else:
            return jsonify({'success': False, 'error': 'Người dùng đã hủy chọn thư mục'})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/shutdown', methods=['POST'])
def shutdown():
    """Tắt hoàn toàn ứng dụng"""
    def kill():
        import time
        time.sleep(0.5)
        os._exit(0)
    threading.Thread(target=kill).start()
    return jsonify({'success': True})


if __name__ == '__main__':
    import socket
    import threading, webbrowser
    
    # Check if the port is already in use (app is already running)
    port = 8899
    is_running = False
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(('127.0.0.1', port)) == 0:
            is_running = True
            
    if is_running:
        print("Server is already running! Opening the browser instead...")
        webbrowser.open_new("http://localhost:8899")
    else:
        print("\n" + "="*60)
        print("🎬 YOUTUBE DOWNLOADER WEB UI")
        print("="*60)
        print(f"🌐 Mở trình duyệt: http://localhost:{port}")
        print(f"📁 Thư mục download: {os.path.abspath(downloader.download_path)}")
        print("="*60)
        print("Nhấn Ctrl+C để dừng server\n")
        
        def open_browser():
            webbrowser.open_new(f"http://localhost:{port}")
        threading.Timer(1.5, open_browser).start()

        app.run(host='0.0.0.0', port=port, debug=False, threaded=True)
