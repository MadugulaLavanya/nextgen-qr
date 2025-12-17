// Configuration
const API_BASE_URL = 'http://localhost:8000/api';

// State
let cameraStream = null;
let scanningActive = false;
let scanInterval = null;

// DOM Elements
const elements = {
    // Tabs
    tabBtns: document.querySelectorAll('.tab-btn'),
    cameraTab: document.getElementById('cameraTab'),
    uploadTab: document.getElementById('uploadTab'),

    // Camera
    cameraVideo: document.getElementById('cameraVideo'),
    cameraCanvas: document.getElementById('cameraCanvas'),
    cameraStatus: document.getElementById('cameraStatus'),
    startCameraBtn: document.getElementById('startCameraBtn'),
    stopCameraBtn: document.getElementById('stopCameraBtn'),

    // Upload
    fileInput: document.getElementById('fileInput'),

    // Results
    resultsSection: document.getElementById('resultsSection'),
    closeResultsBtn: document.getElementById('closeResultsBtn'),
    riskCircle: document.getElementById('riskCircle'),
    riskFill: document.getElementById('riskFill'),
    riskScore: document.getElementById('riskScore'),
    riskLabel: document.getElementById('riskLabel'),
    contentType: document.getElementById('contentType'),
    category: document.getElementById('category'),
    contentPreview: document.getElementById('contentPreview'),
    anomaliesContainer: document.getElementById('anomaliesContainer'),
    anomaliesList: document.getElementById('anomaliesList'),
    recommendationBox: document.getElementById('recommendationBox'),
    recommendationText: document.getElementById('recommendationText'),

    // History
    historyList: document.getElementById('historyList'),
    riskFilter: document.getElementById('riskFilter'),

    // Stats
    totalScans: document.getElementById('totalScans'),
    avgRisk: document.getElementById('avgRisk'),

    // Loading
    loadingOverlay: document.getElementById('loadingOverlay'),
    toastContainer: document.getElementById('toastContainer')
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
    loadHistory();
    loadStats();
});

// Event Listeners
function initializeEventListeners() {
    // Tab switching
    elements.tabBtns.forEach(btn => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });

    // Camera controls
    elements.startCameraBtn.addEventListener('click', startCamera);
    elements.stopCameraBtn.addEventListener('click', stopCamera);

    // File upload
    elements.fileInput.addEventListener('change', handleFileUpload);

    // Results
    elements.closeResultsBtn.addEventListener('click', closeResults);

    // History filter
    elements.riskFilter.addEventListener('change', loadHistory);
}

// Tab Switching
function switchTab(tabName) {
    // Update tab buttons
    elements.tabBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });

    // Update tab content
    elements.cameraTab.classList.toggle('active', tabName === 'camera');
    elements.uploadTab.classList.toggle('active', tabName === 'upload');

    // Stop camera if switching away
    if (tabName !== 'camera' && cameraStream) {
        stopCamera();
    }
}

// Camera Functions
async function startCamera() {
    try {
        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'environment', width: { ideal: 1280 }, height: { ideal: 720 } }
        });

        elements.cameraVideo.srcObject = cameraStream;
        elements.startCameraBtn.style.display = 'none';
        elements.stopCameraBtn.style.display = 'inline-flex';

        updateCameraStatus('Scanning...', true);
        scanningActive = true;
        startScanning();

        showToast('Camera started', 'success');
    } catch (error) {
        console.error('Camera error:', error);
        showToast('Failed to access camera', 'error');
        updateCameraStatus('Camera unavailable', false);
    }
}

function stopCamera() {
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }

    scanningActive = false;
    if (scanInterval) {
        clearInterval(scanInterval);
        scanInterval = null;
    }

    elements.cameraVideo.srcObject = null;
    elements.startCameraBtn.style.display = 'inline-flex';
    elements.stopCameraBtn.style.display = 'none';

    updateCameraStatus('Ready to scan', false);
}

function updateCameraStatus(text, active) {
    const statusDot = elements.cameraStatus.querySelector('.status-dot');
    const statusText = elements.cameraStatus.querySelector('span');

    statusText.textContent = text;
    statusDot.style.background = active ? 'var(--safe)' : 'var(--text-muted)';
}

function startScanning() {
    scanInterval = setInterval(() => {
        if (!scanningActive) return;

        const canvas = elements.cameraCanvas;
        const video = elements.cameraVideo;

        if (video.readyState === video.HAVE_ENOUGH_DATA) {
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;

            const ctx = canvas.getContext('2d');
            ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

            const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
            const code = jsQR(imageData.data, imageData.width, imageData.height);

            if (code) {
                scanningActive = false;
                updateCameraStatus('QR Code detected!', true);
                scanFromCamera(code.data);
            }
        }
    }, 300);
}

// File Upload
async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;

    showLoading(true);

    const reader = new FileReader();
    reader.onload = async (e) => {
        try {
            // Create image element
            const img = new Image();
            img.onload = () => {
                // Draw to canvas
                const canvas = document.createElement('canvas');
                canvas.width = img.width;
                canvas.height = img.height;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(img, 0, 0);

                // Try to decode QR code
                const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
                const code = jsQR(imageData.data, imageData.width, imageData.height);

                if (code) {
                    analyzeContent(code.data);
                } else {
                    showLoading(false);
                    showToast('No QR code found in image', 'error');
                }
            };
            img.onerror = () => {
                showLoading(false);
                showToast('Failed to load image', 'error');
            };
            img.src = e.target.result;
        } catch (error) {
            showLoading(false);
            showToast('Failed to process image', 'error');
        }
    };
    reader.readAsDataURL(file);
}

// API Functions
async function scanFromCamera(decodedContent) {
    showLoading(true);

    try {
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                content: decodedContent,
                metadata: { source: 'camera' }
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Analysis failed');
        }

        const result = await response.json();
        displayResults(result);
        loadHistory();
        loadStats();

        showToast('QR code scanned successfully', 'success');
    } catch (error) {
        console.error('Scan error:', error);
        showToast(error.message || 'Failed to analyze QR code', 'error');

        // Resume scanning if camera is active
        if (cameraStream) {
            setTimeout(() => {
                scanningActive = true;
                updateCameraStatus('Scanning...', true);
            }, 2000);
        }
    } finally {
        showLoading(false);
    }
}

async function scanImage(imageData) {
    showLoading(true);

    try {
        const response = await fetch(`${API_BASE_URL}/scan`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ image_data: imageData })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Scan failed');
        }

        const result = await response.json();
        displayResults(result.analysis);
        loadHistory();
        loadStats();

        showToast('QR code scanned successfully', 'success');
    } catch (error) {
        console.error('Scan error:', error);
        showToast(error.message || 'Failed to scan image', 'error');
    } finally {
        showLoading(false);
    }
}

async function analyzeContent(content) {
    showLoading(true);

    try {
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ content })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Analysis failed');
        }

        const result = await response.json();
        displayResults(result);
        loadHistory();
        loadStats();

        showToast('Analysis complete', 'success');
    } catch (error) {
        console.error('Analysis error:', error);
        showToast(error.message || 'Failed to analyze content', 'error');

        // Resume scanning if it was active
        if (cameraStream) {
            setTimeout(() => {
                scanningActive = true;
                updateCameraStatus('Scanning...', true);
            }, 2000);
        }
    } finally {
        showLoading(false);
    }
}

async function loadHistory() {
    try {
        const riskLevel = elements.riskFilter.value;
        const url = `${API_BASE_URL}/history?limit=50${riskLevel ? `&risk_level=${riskLevel}` : ''}`;

        const response = await fetch(url);
        if (!response.ok) throw new Error('Failed to load history');

        const history = await response.json();
        displayHistory(history);
    } catch (error) {
        console.error('History error:', error);
    }
}

async function loadStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/stats?days=30`);
        if (!response.ok) throw new Error('Failed to load stats');

        const stats = await response.json();
        elements.totalScans.textContent = stats.total_scans;
        elements.avgRisk.textContent = stats.average_risk_score.toFixed(2);
    } catch (error) {
        console.error('Stats error:', error);
    }
}

// Display Functions
function displayResults(analysis) {
    // Show results section
    elements.resultsSection.style.display = 'block';
    elements.resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

    // Risk score
    const riskScore = analysis.risk_score;
    const riskLevel = analysis.risk_level;

    elements.riskScore.textContent = riskScore.toFixed(2);
    elements.riskLabel.textContent = riskLevel.toUpperCase();

    // Update risk circle
    const circumference = 2 * Math.PI * 70;
    const offset = circumference - (riskScore * circumference);
    elements.riskFill.style.strokeDashoffset = offset;

    // Color based on risk level
    const riskColors = {
        safe: 'var(--safe)',
        low: 'var(--low)',
        medium: 'var(--medium)',
        high: 'var(--high)',
        critical: 'var(--critical)'
    };

    const color = riskColors[riskLevel] || 'var(--primary)';
    elements.riskFill.style.stroke = color;
    elements.riskScore.style.color = color;
    elements.riskLabel.style.color = color;

    // Content info
    elements.contentType.textContent = analysis.content_type.replace('_', ' ').toUpperCase();
    elements.category.textContent = analysis.category;
    elements.contentPreview.textContent = analysis.details.raw_content;

    // Anomalies
    if (analysis.anomalies && analysis.anomalies.length > 0) {
        elements.anomaliesContainer.style.display = 'block';
        elements.anomaliesList.innerHTML = analysis.anomalies.map(anomaly => `
            <div class="anomaly-item severity-${anomaly.severity}">
                <div class="anomaly-type">${anomaly.type.replace('_', ' ')}</div>
                <div class="anomaly-description">${anomaly.description}</div>
            </div>
        `).join('');
    } else {
        elements.anomaliesContainer.style.display = 'none';
    }

    // Recommendation
    elements.recommendationText.textContent = analysis.recommendation;

    // Update recommendation box color
    const recommendationIcons = {
        safe: '✅',
        low: 'ℹ️',
        medium: '⚠️',
        high: '⚠️',
        critical: '🚨'
    };

    elements.recommendationBox.querySelector('.recommendation-icon').textContent =
        recommendationIcons[riskLevel] || 'ℹ️';
    elements.recommendationBox.style.borderLeft = `3px solid ${color}`;
}

function displayHistory(history) {
    if (!history || history.length === 0) {
        elements.historyList.innerHTML = `
            <div class="empty-state">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
                    <path d="M12 2v20M2 12h20"/>
                </svg>
                <p>No scans yet</p>
                <span>Start scanning to see your history</span>
            </div>
        `;
        return;
    }

    elements.historyList.innerHTML = history.map(item => {
        const date = new Date(item.timestamp);
        const timeAgo = getTimeAgo(date);

        return `
            <div class="history-item" onclick="showHistoryDetails(${item.id})">
                <div class="history-risk ${item.risk_level}">
                    ${item.risk_score.toFixed(1)}
                </div>
                <div class="history-content">
                    <div class="history-type">${item.content_type.replace('_', ' ')}</div>
                    <div class="history-text">${escapeHtml(item.content)}</div>
                </div>
                <div class="history-time">${timeAgo}</div>
            </div>
        `;
    }).join('');
}

function closeResults() {
    elements.resultsSection.style.display = 'none';

    // Resume scanning if camera is active
    if (cameraStream && !scanningActive) {
        scanningActive = true;
        updateCameraStatus('Scanning...', true);
    }
}

// Utility Functions
function showLoading(show) {
    elements.loadingOverlay.classList.toggle('active', show);
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            ${type === 'success' ? '<polyline points="20 6 9 17 4 12"/>' :
            type === 'error' ? '<circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>' :
                '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>'}
        </svg>
        <span>${message}</span>
    `;

    elements.toastContainer.appendChild(toast);

    setTimeout(() => {
        toast.style.animation = 'slideInRight 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function getTimeAgo(date) {
    const seconds = Math.floor((new Date() - date) / 1000);

    const intervals = {
        year: 31536000,
        month: 2592000,
        week: 604800,
        day: 86400,
        hour: 3600,
        minute: 60
    };

    for (const [unit, secondsInUnit] of Object.entries(intervals)) {
        const interval = Math.floor(seconds / secondsInUnit);
        if (interval >= 1) {
            return `${interval} ${unit}${interval > 1 ? 's' : ''} ago`;
        }
    }

    return 'Just now';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showHistoryDetails(id) {
    // This could be expanded to show full details in a modal
    console.log('Show details for scan ID:', id);
}

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (cameraStream) {
        stopCamera();
    }
});
