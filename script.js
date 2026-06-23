// ==================== CONFIG & DEBUG ====================
const DEBUG = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';

function log(...args) {
    if (DEBUG) console.log('[FitBuddy]', ...args);
}

function logError(...args) {
    console.error('[FitBuddy ERROR]', ...args);
}

// ==================== API BASE URL ====================
// Auto-detects backend. Works for:
// - Same-origin (FastAPI serves HTML): window.location.origin
// - Separate dev ports: set FITBUDDY_API_URL in your env or override below
const API_BASE_URL = (function() {
    // If running from file:// or a non-FastAPI dev server, point to the backend explicitly
    if (window.location.protocol === 'file:') {
        return 'http://localhost:8000';
    }
    // Live Server / VS Code (port 5500) → backend on 8000
    if (window.location.port === '5500' || window.location.port === '3000') {
        return 'http://localhost:8000';
    }
    return window.location.origin;
})();

log('API Base URL:', API_BASE_URL);

// ==================== AUTHENTICATION ====================
function getToken() {
    return localStorage.getItem('fitbuddy_token');
}

function isAuthenticated() {
    return !!getToken();
}

function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = 'login.html';
    }
}

function logout() {
    localStorage.removeItem('fitbuddy_token');
    localStorage.removeItem('fitbuddy_user_id');
    localStorage.removeItem('fitbuddy_user_name');
    window.location.href = 'index.html';
}

// ==================== ERROR MESSAGE PARSER ====================
function parseErrorMessage(error, response) {
    // Network / fetch failure (no response at all)
    if (!response && error) {
        if (error.name === 'TypeError' && error.message.includes('fetch')) {
            return '⚠️ Cannot connect to server. Make sure the backend is running at ' + API_BASE_URL;
        }
        return '⚠️ Network error: ' + error.message;
    }

    // HTTP error with a response
    if (response) {
        switch (response.status) {
            case 400: return null; // Will be filled by response body detail
            case 401: return '🔒 Invalid email or password.';
            case 403: return '🚫 Access denied.';
            case 404: return '❌ API endpoint not found. Backend may be misconfigured.';
            case 409: return '📧 Email already registered. Try logging in instead.';
            case 422: return '⚠️ Invalid data submitted. Please check your inputs.';
            case 500: return '🔥 Server error. Check backend logs.';
            case 502: return '🔥 Backend unavailable (502). Try again shortly.';
            case 503: return '🔥 Service unavailable. Try again shortly.';
            default:  return `⚠️ Request failed (HTTP ${response.status}).`;
        }
    }

    return '⚠️ An unexpected error occurred.';
}

// ==================== API REQUEST HELPER ====================
async function makeRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const headers = { 'Content-Type': 'application/json' };

    const token = getToken();
    if (token) headers['Authorization'] = `Bearer ${token}`;

    const config = {
        ...options,
        headers: { ...headers, ...(options.headers || {}) }
    };

    log(`→ ${config.method || 'GET'} ${url}`);

    let response;
    try {
        response = await fetch(url, config);
    } catch (networkError) {
        logError('Network failure:', networkError);
        throw new Error(parseErrorMessage(networkError, null));
    }

    log(`← ${response.status} ${response.statusText}`);

    // 401 = invalid/expired token, 403 = missing/malformed auth header (e.g. no
    // token present at all). Both mean "not actually logged in" — treat the
    // same way so pages never try to render data for a null/absent user.
    if (response.status === 401 || response.status === 403) {
        logout();
        return null;
    }

    if (!response.ok) {
        let detail = parseErrorMessage(null, response);
        try {
            const body = await response.json();
            if (body.detail) detail = body.detail;
        } catch (_) {}
        logError('API error:', detail);
        throw new Error(detail);
    }

    return response.json();
}

// ==================== FORM VALIDATION ====================
function validateEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function validatePassword(password) {
    return password.length >= 8;
}

// ==================== UI HELPERS ====================
function showError(message, elementId) {
    if (elementId) {
        const el = document.getElementById(elementId);
        if (el) { el.textContent = message; el.style.display = 'block'; }
    } else {
        alert(message);
    }
}

function hideError(elementId) {
    const el = document.getElementById(elementId);
    if (el) el.style.display = 'none';
}

function showSuccess(message, elementId) {
    if (elementId) {
        const el = document.getElementById(elementId);
        if (el) { el.textContent = message; el.style.display = 'block'; }
    }
}

function setButtonLoading(btn, loading, originalText) {
    if (loading) {
        btn.disabled = true;
        btn.dataset.originalText = btn.textContent;
        btn.textContent = 'Please wait...';
    } else {
        btn.disabled = false;
        btn.textContent = originalText || btn.dataset.originalText || 'Submit';
    }
}

function showNotification(message, type = 'info', duration = 4000) {
    const colors = { success: '#10B981', error: '#EF4444', info: '#3B82F6', warning: '#F59E0B' };
    const notification = document.createElement('div');
    notification.textContent = message;
    notification.style.cssText = `
        position:fixed;top:20px;right:20px;padding:1rem 1.25rem;
        background:${colors[type] || colors.info};color:white;
        border-radius:8px;z-index:9999;max-width:400px;
        box-shadow:0 4px 12px rgba(0,0,0,0.2);font-size:0.9rem;
        animation:slideIn .3s ease;
    `;
    document.body.appendChild(notification);
    if (duration > 0) setTimeout(() => notification.remove(), duration);
    return notification;
}

// ==================== LOCAL STORAGE HELPERS ====================
function saveToLocal(key, value) { localStorage.setItem(key, JSON.stringify(value)); }
function getFromLocal(key) {
    try { return JSON.parse(localStorage.getItem(key)); } catch { return null; }
}
function removeFromLocal(key) { localStorage.removeItem(key); }

// ==================== UTILITY ====================
function formatDate(date) {
    return new Date(date).toLocaleDateString('en-US', { year:'numeric', month:'short', day:'numeric' });
}
function calculateBMI(weight, height) {
    if (weight && height) return (weight / Math.pow(height / 100, 2)).toFixed(1);
    return null;
}
function getBMICategory(bmi) {
    if (bmi < 18.5) return 'Underweight';
    if (bmi < 25)   return 'Normal weight';
    if (bmi < 30)   return 'Overweight';
    return 'Obese';
}
function debounce(func, wait) {
    let timeout;
    return function(...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}

// ==================== SMOOTH SCROLL ====================
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) target.scrollIntoView({ behavior: 'smooth' });
    });
});

// ==================== GLOBAL ERROR BOUNDARY ====================
window.addEventListener('error', (event) => logError('Global error:', event.error));
window.addEventListener('unhandledrejection', (event) => logError('Unhandled promise:', event.reason));

// ==================== FEATURE DETECTION ====================
const features = {
    localStorage: typeof Storage !== 'undefined',
    speechRecognition: 'webkitSpeechRecognition' in window || 'SpeechRecognition' in window,
    fetch: 'fetch' in window,
};
log('Features:', features);

function isMobile() { return window.innerWidth <= 768; }
