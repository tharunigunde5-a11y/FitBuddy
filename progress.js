/* ====================================================================
   progress.js
   ====================================================================
   ADDITIVE ONLY. Shared helpers for the new Progress/Goals/Wellness/
   Analytics/Achievements pages. Loaded ALONGSIDE script.js (not instead
   of it) so all existing functions (getToken, logout, API_BASE_URL,
   makeRequest, calculateBMI, etc.) remain available and untouched.

   Include order in new pages:
     <script src="script.js"></script>
     <script src="progress.js"></script>
========================================================================*/

/* ---------- Auth guard for new pages ---------- */
// Tracks whether this page is allowed to talk to the API at all. Set once,
// synchronously, before any other script on the page runs.
let __fbSessionValid = false;
(function () {
    if (typeof requireAuth === 'function') {
        requireAuth();
    }
    // requireAuth() only checks that *a* token string exists in localStorage —
    // it can't verify the token is still valid (that requires a round trip).
    // We still gate on it here so pages never attempt to render data when
    // there is clearly no session at all (the most common cause of
    // "Cannot read properties of null" crashes on page load).
    __fbSessionValid = typeof isAuthenticated === 'function' ? isAuthenticated() : false;
})();

/* ---------- Generic API call wrapper using existing makeRequest/getToken ---------- */
async function progressApi(endpoint, options = {}) {
    // Never let a page fire an API call (and then crash trying to read the
    // response) when there's no valid session. requireAuth() above already
    // triggers the redirect to login.html; this just stops this call from
    // running at all and hands callers a clean rejected promise instead of
    // a confusing null/undefined response to destructure.
    if (!__fbSessionValid) {
        throw new Error('Not authenticated — redirecting to login.');
    }
    // makeRequest is defined in script.js and already attaches the JWT
    // token + API_BASE_URL + error parsing. We just reuse it.
    const result = await makeRequest(endpoint, options);
    if (result === null) {
        // makeRequest() returns null specifically when the backend responded
        // with 401/403 (session expired mid-use) and has already triggered
        // logout()+redirect. Treat it the same as "not authenticated" so
        // callers don't try to read properties off a null result.
        throw new Error('Session expired — redirecting to login.');
    }
    return result;
}

/* ---------- Sidebar nav active-state helper ---------- */
function highlightActiveNav() {
    const page = window.location.pathname.split('/').pop();
    document.querySelectorAll('.fb-nav-link').forEach(link => {
        if (link.getAttribute('href') === page) {
            link.classList.add('active');
        }
    });
}

/* ---------- Chart.js color palette (matches existing CSS variables) ---------- */
const FB_CHART_COLORS = {
    primary: '#22C55E',
    primaryFaint: 'rgba(34, 197, 94, 0.15)',
    secondary: '#16A34A',
    accent: '#3B82F6',
    accentFaint: 'rgba(59, 130, 246, 0.15)',
    error: '#EF4444',
    text: '#111827',
    textLight: '#6B7280',
    border: '#E5E7EB'
};

function fbChartDefaults() {
    if (typeof Chart === 'undefined') return;
    Chart.defaults.font.family = "'Inter', -apple-system, sans-serif";
    Chart.defaults.color = FB_CHART_COLORS.textLight;
}

/* ---------- Date helpers ---------- */
function fbFormatShortDate(isoDate) {
    const d = new Date(isoDate + 'T00:00:00');
    return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
}

function fbToday() {
    return new Date().toISOString().slice(0, 10);
}

/* ---------- Toast / notification fallback ---------- */
function fbNotify(message, type = 'info') {
    if (typeof showNotification === 'function') {
        showNotification(message, type);
    } else {
        alert(message);
    }
}

/* ---------- Badge rendering helper (shared by dashboard + achievements page) ---------- */
function renderBadgeCard(badge, unlocked) {
    const card = document.createElement('div');
    card.className = 'fb-badge-card' + (unlocked ? ' fb-badge-unlocked' : ' fb-badge-locked');
    card.innerHTML = `
        <div class="fb-badge-icon">${badge.badge_icon || '🏅'}</div>
        <div class="fb-badge-name">${badge.badge_name}</div>
        <div class="fb-badge-desc">${badge.description || ''}</div>
    `;
    return card;
}

/* ---------- Simple progress bar renderer ---------- */
function renderProgressBar(container, percent, label) {
    container.innerHTML = `
        <div class="fb-progress-label">${label || ''} <span>${percent}%</span></div>
        <div class="fb-progress-track">
            <div class="fb-progress-fill" style="width:${Math.min(Math.max(percent, 0), 100)}%"></div>
        </div>
    `;
}

document.addEventListener('DOMContentLoaded', highlightActiveNav);
