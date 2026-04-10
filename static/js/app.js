// DOM Elements
const form = document.getElementById('downloadForm');
const urlsTextarea = document.getElementById('urls');
const downloadBtn = document.getElementById('downloadBtn');
const progressSection = document.getElementById('progressSection');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const currentUrl = document.getElementById('currentUrl');
const resultsSection = document.getElementById('resultsSection');
const resultsList = document.getElementById('resultsList');

const changePathBtn = document.getElementById('changePathBtn');
const downloadPathInput = document.getElementById('downloadPath');

// ============================================
// Cache Logic (Lưu lựa chọn cũ)
// ============================================

function saveSettings() {
    const format = document.querySelector('input[name="format"]:checked').value;
    const quality = document.getElementById('quality').value;
    const threads = document.getElementById('threads').value;
    const maxVideos = document.getElementById('maxVideos').value;
    const skipDownloaded = document.getElementById('skipDownloaded').checked;
    
    localStorage.setItem('yt_downloader_settings', JSON.stringify({
        format, quality, threads, maxVideos, skipDownloaded
    }));
}

function loadSettings() {
    try {
        const saved = JSON.parse(localStorage.getItem('yt_downloader_settings'));
        if (saved) {
            // Restore format
            if (saved.format) {
                const formatRadio = document.querySelector(input[name="format"][value="${saved.format}"]);
                if (formatRadio) formatRadio.checked = true;
            }
            // Restore quality
            if (saved.quality) {
                document.getElementById('quality').value = saved.quality;
            }
            // Restore threads
            if (saved.threads) {
                document.getElementById('threads').value = saved.threads;
            }
            // Restore skipDownloaded
            if (saved.skipDownloaded !== undefined) {
                document.getElementById('skipDownloaded').checked = saved.skipDownloaded;
            }
            // Restore maxVideos
            if (saved.maxVideos) {
                document.getElementById('maxVideos').value = saved.maxVideos;
            }
        }
    } catch(e) { console.error('Error loading settings', e); }
}

// Add event listeners to save settings on change safely
document.querySelectorAll('input[name="format"]').forEach(radio => radio.addEventListener('change', saveSettings));

const elQuality = document.getElementById('quality');
if(elQuality) elQuality.addEventListener('change', saveSettings);

const elThreads = document.getElementById('threads');
if(elThreads) elThreads.addEventListener('change', saveSettings);

const elMaxVideos = document.getElementById('maxVideos');
if(elMaxVideos) elMaxVideos.addEventListener('change', saveSettings);

const elSkip = document.getElementById('skipDownloaded');
if(elSkip) elSkip.addEventListener('change', saveSettings);

// Load settings on init
loadSettings();

// Download button handler
downloadBtn.addEventListener('click', () => startDownload(urlsTextarea.value.trim()));

changePathBtn.addEventListener('click', async () => {
    try {
        changePathBtn.disabled = true;
        const response = await fetch('/api/change_download_path', { method: 'POST' });
        const data = await response.json();
        
        if (data.success) {
            downloadPathInput.value = data.path;
        } else if (data.error && data.error !== 'Người dùng đã hủy chọn thư mục') {
            alert('Lỗi thay đổi thư mục: ' + data.error);
        }
    } catch (error) {
        console.error('Error changing path:', error);
        alert('Lỗi kết nối tới server.');
    } finally {
        changePathBtn.disabled = false;
    }
});



async function startDownload(urlsToDownload) {
    const urls = urlsToDownload;
    const format = document.querySelector('input[name="format"]:checked').value;
    const quality = document.getElementById('quality').value;
    const threads = document.getElementById('threads').value;
    const maxVideos = document.getElementById('maxVideos').value;
    const skipDownloaded = document.getElementById('skipDownloaded').checked;
    
    if (!urls) {
        alert('Vui lòng nhập ít nhất 1 URL!');
        return;
    }
    
    // Disable button
    downloadBtn.disabled = true;
    downloadBtn.querySelector('.btn-text').style.display = 'none';
    downloadBtn.querySelector('.btn-loading').style.display = 'inline';
    
    // Show progress
    progressSection.style.display = 'block';
    resultsSection.style.display = 'none';
    progressFill.style.width = '0%';
    progressText.textContent = 'Đang gửi yêu cầu...';
    currentUrl.textContent = '';
    
    try {
        // Start download
        const response = await fetch('/api/download', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ urls, format, quality, threads, maxVideos, skipDownloaded })
        });
        
        const data = await response.json();
        
        if (!data.success) {
            throw new Error(data.error || 'Lỗi không xác định');
        }
        
        // Show validation errors if any
        if (data.errors && data.errors.length > 0) {
            console.log('Validation errors:', data.errors);
        }
        
        // Listen for progress updates
        const eventSource = new EventSource(`/api/progress/${data.task_id}`);
        
        eventSource.onmessage = (event) => {
            const task = JSON.parse(event.data);
            
            if (task.error) {
                eventSource.close();
                showError(task.error);
                return;
            }
            
            // Update progress
            const percent = task.total > 0 ? (task.completed / task.total) * 100 : 0;
            progressFill.style.width = `${percent}%`;
            progressText.textContent = task.progress_text || `Đang tải ${task.completed}/${task.total}`;
            currentUrl.textContent = task.current || '';
            
            // Check if completed
            if (task.status === 'completed') {
                eventSource.close();
                showResults(task);
            }
        };
        
        eventSource.onerror = () => {
            eventSource.close();
            showError('Mất kết nối với server');
        };
        
    } catch (error) {
        showError(error.message);
    }
}

function showResults(task) {
    progressText.textContent = `✅ Hoàn thành ${task.completed}/${task.total}`;
    progressFill.style.width = '100%';
    currentUrl.textContent = '';
    
    // Show results
    resultsSection.style.display = 'block';
    resultsList.innerHTML = '';
    
    task.results.forEach((result, index) => {
        const li = document.createElement('li');
        const statusClass = result.status === 'success' ? 'success' : 'error';
        const statusIcon = result.status === 'success' ? '✅' : '❌';
        const message = result.message ? ` - ${result.message}` : '';
        
        li.innerHTML = `
            <span class="${statusClass}">${statusIcon}</span>
            <span>${result.url.substring(0, 50)}...${message}</span>
        `;
        resultsList.appendChild(li);
    });
    
    // Re-enable button
    downloadBtn.disabled = false;
    downloadBtn.querySelector('.btn-text').style.display = 'inline';
    downloadBtn.querySelector('.btn-loading').style.display = 'none';
}

function showError(message) {
    progressText.textContent = `❌ Lỗi: ${message}`;
    progressFill.style.width = '0%';
    progressFill.style.background = 'var(--error)';
    
    // Re-enable button
    downloadBtn.disabled = false;
    downloadBtn.querySelector('.btn-text').style.display = 'inline';
    downloadBtn.querySelector('.btn-loading').style.display = 'none';
    
    setTimeout(() => {
        progressFill.style.background = '';
    }, 3000);
}

// ====== Shutdown Handler ======
const shutdownBtn = document.getElementById('shutdownBtn');
if (shutdownBtn) {
    shutdownBtn.addEventListener('click', async () => {
        if(confirm('Bạn có chắc chắn muốn tắt hoàn toàn ứng dụng?')) {
            try {
                await fetch('/api/shutdown', { method: 'POST' });
                document.body.innerHTML = `
                    <div style="display:flex; justify-content:center; align-items:center; height:100vh; flex-direction:column; background-color:var(--bg); color:var(--text); font-family:var(--font);">
                        <h1 style="color:var(--success);">🛑 Ứng dụng đã tắt!</h1>
                        <p style="color:var(--text-light); margin-top: 10px;">Bạn có thể đóng trình duyệt này lại an toàn. Để sử dụng tiếp, hãy khởi động lại ứng dụng.</p>
                    </div>`;
            } catch (e) {
                console.error('Lỗi khi tắt ứng dụng:', e);
            }
        }
    });
}
