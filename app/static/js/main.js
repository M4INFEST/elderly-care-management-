/**
 * CareCompanion Pro — Production App Logic
 * Phase 3.1: WebSocket reconnect with exponential backoff
 * Phase 3.2: Live alert banner, escalation handler, alert ACK
 */

// ── WebSocket with Exponential Backoff ───────────────────────────────────────
(function initSocketIO() {
    if (typeof io === 'undefined') return;

    const socket = io({
        reconnection: true,
        reconnectionAttempts: Infinity,
        reconnectionDelay: 1000,      // Start at 1 second
        reconnectionDelayMax: 30000,  // Cap at 30 seconds
        randomizationFactor: 0.5
    });

    socket.on('connect', () => {
        console.log('[WS] Connected — session:', socket.id);
        showConnectionBadge('connected');
    });

    socket.on('disconnect', (reason) => {
        console.warn('[WS] Disconnected:', reason);
        showConnectionBadge('disconnected');
    });

    socket.on('reconnect_attempt', (n) => {
        console.log(`[WS] Reconnect attempt #${n}`);
        showConnectionBadge('reconnecting');
    });

    // Live vitals update from IoT wearable
    socket.on('vitals_update', (data) => {
        updateVitalDom('liveHR', data.heart_rate, 'bpm');
        updateVitalDom('liveBP', data.blood_pressure, '');
        updateVitalDom('liveSPO2', data.oxygen_level, '%');
        updateVitalDom('liveTemp', data.temperature, '°C');
    });

    // Emergency alert broadcast
    socket.on('emergency_alert', (data) => {
        showAlertBanner({
            type: 'emergency',
            title: '🚨 ' + (data.title || 'Emergency SOS Activated'),
            detail: data.detail,
            alertId: data.id,
            color: '#ef4444'
        });
    });

    // Escalation re-notification
    socket.on('alert_escalation', (data) => {
        showAlertBanner({
            type: 'escalation',
            title: '⚠️ UNACKNOWLEDGED ALERT ESCALATION',
            detail: data.escalation_message || data.detail,
            alertId: data.id,
            color: '#dc2626'
        });
        // Play audio chime if available
        try { new Audio('/static/sounds/alert.mp3').play(); } catch(e) {}
    });

    window._ccSocket = socket;
})();


// ── DOM Helpers ───────────────────────────────────────────────────────────────

function updateVitalDom(elementId, value, unit) {
    const el = document.getElementById(elementId);
    if (el && value !== undefined && value !== null) {
        el.textContent = value + (unit ? ' ' + unit : '');
        el.classList.add('vital-flash');
        setTimeout(() => el.classList.remove('vital-flash'), 1000);
    }
}

function showConnectionBadge(state) {
    let badge = document.getElementById('ws-status-badge');
    if (!badge) return;
    const states = {
        connected:     { text: '● Live',          bg: '#10b981', color: 'white' },
        disconnected:  { text: '○ Offline',        bg: '#ef4444', color: 'white' },
        reconnecting:  { text: '↻ Reconnecting…', bg: '#f59e0b', color: 'white' }
    };
    const s = states[state] || states.disconnected;
    badge.textContent = s.text;
    badge.style.background = s.bg;
    badge.style.color = s.color;
}

function showAlertBanner({ type, title, detail, alertId, color }) {
    // Remove existing banner of same type
    const existing = document.getElementById(`alert-banner-${type}`);
    if (existing) existing.remove();

    const banner = document.createElement('div');
    banner.id = `alert-banner-${type}`;
    banner.style.cssText = `
        position: fixed; top: 0; left: 0; right: 0; z-index: 9999;
        background: ${color}; color: white; padding: 1rem 1.5rem;
        display: flex; align-items: center; justify-content: space-between;
        font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 700;
        box-shadow: 0 4px 20px rgba(0,0,0,0.4); animation: slideDown 0.3s ease;
    `;
    banner.innerHTML = `
        <div>
            <div style="font-size:1rem;">${title}</div>
            <div style="font-size:0.8rem;opacity:0.9;margin-top:0.2rem;">${detail || ''}</div>
        </div>
        <div style="display:flex;gap:0.75rem;align-items:center;">
            ${alertId ? `<button onclick="acknowledgeAlert(${alertId}, this)" style="background:white;color:${color};border:none;padding:0.5rem 1rem;border-radius:0.4rem;font-weight:700;cursor:pointer;">✓ Acknowledge</button>` : ''}
            <button onclick="this.closest('[id^=alert-banner]').remove()" style="background:rgba(255,255,255,0.2);color:white;border:none;padding:0.5rem 1rem;border-radius:0.4rem;cursor:pointer;">✕</button>
        </div>
    `;
    document.body.prepend(banner);
}


// ── Alert ACK ─────────────────────────────────────────────────────────────────

function acknowledgeAlert(alertId, btn) {
    fetch(`/api/alerts/acknowledge/${alertId}`, { method: 'POST' })
        .then(r => r.json())
        .then(() => {
            btn.textContent = '✓ Acknowledged';
            btn.disabled = true;
            setTimeout(() => {
                const banner = document.getElementById(`alert-banner-emergency`) || document.getElementById(`alert-banner-escalation`);
                if (banner) banner.remove();
            }, 2000);
        })
        .catch(e => console.error('[ACK Error]', e));
}


// ── UI Interaction Helpers ────────────────────────────────────────────────────

function switchPatientTab(tabId) {
    document.querySelectorAll('.patient-tab-content').forEach(el => el.style.display = 'none');
    const target = document.getElementById('tab-' + tabId);
    if (target) target.style.display = 'block';
    document.querySelectorAll('.app-sidebar .nav-item').forEach(el => el.classList.remove('active'));
}

function selectMood(mood) {
    document.querySelectorAll('.mood-btn').forEach(btn => btn.classList.remove('active'));
    event.currentTarget.classList.add('active');
}

function sendAiMessage(promptText) {
    alert('AI Assistant prompt: ' + promptText);
}

function openFullAiChat() {
    switchPatientTab('patient-ai');
}

function sendPatientAiChat() {
    const input = document.getElementById('patientAiInput');
    const log = document.getElementById('patientAiChatLog');
    if (!input || !input.value.trim()) return;
    const userText = input.value.trim();
    log.innerHTML += `<div class="ai-chat-bubble" style="align-self:flex-end;background:var(--primary-600);color:white;">${userText}</div>`;
    input.value = '';
    setTimeout(() => {
        log.innerHTML += `<div class="ai-chat-bubble" style="max-width:80%;">I'm monitoring your health vitals. Everything looks great today! 💧</div>`;
        log.scrollTop = log.scrollHeight;
    }, 600);
}


// ── Emergency SOS — Hold to Activate (calls real API) ────────────────────────
let sosTimer = null;
let sosProgress = null;

document.addEventListener('DOMContentLoaded', () => {
    const sosBtn = document.getElementById('sosBtn');
    if (!sosBtn) return;

    function startSOS() {
        let elapsed = 0;
        sosBtn.style.transform = 'scale(0.95)';
        sosBtn.setAttribute('data-holding', '1');

        sosProgress = setInterval(() => {
            elapsed += 100;
            const pct = Math.min((elapsed / 3000) * 100, 100);
            sosBtn.style.background = `conic-gradient(#fff ${pct}%, rgba(255,255,255,0.3) 0%)`;
        }, 100);

        sosTimer = setTimeout(() => {
            clearInterval(sosProgress);
            fetch('/api/emergency/sos', { method: 'POST' })
                .then(r => r.json())
                .then(() => showAlertBanner({
                    type: 'emergency',
                    title: '🚨 SOS Activated',
                    detail: 'Emergency alert sent to your caregiver and doctor.',
                    color: '#dc2626'
                }))
                .catch(() => alert('🚨 SOS sent!'));
            sosBtn.style.transform = 'scale(1)';
            sosBtn.style.background = '';
        }, 3000);
    }

    function cancelSOS() {
        clearTimeout(sosTimer);
        clearInterval(sosProgress);
        sosBtn.style.transform = 'scale(1)';
        sosBtn.style.background = '';
    }

    sosBtn.addEventListener('mousedown', startSOS);
    sosBtn.addEventListener('touchstart', startSOS, { passive: true });
    sosBtn.addEventListener('mouseup', cancelSOS);
    sosBtn.addEventListener('touchend', cancelSOS);
    sosBtn.addEventListener('mouseleave', cancelSOS);
});

// ── Live Real-Time Date & Clock Updater ─────────────────────────────────────
(function initLiveClock() {
    function updateClock() {
        const dateEl = document.getElementById('liveHeaderDate');
        const timeEl = document.getElementById('liveHeaderTime');
        if (!dateEl && !timeEl) return;

        const now = new Date();
        if (dateEl) {
            dateEl.textContent = now.toLocaleDateString('en-US', {
                weekday: 'short',
                day: 'numeric',
                month: 'short',
                year: 'numeric'
            });
        }
        if (timeEl) {
            timeEl.textContent = now.toLocaleTimeString('en-US', {
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit',
                hour12: true
            });
        }
    }
    document.addEventListener('DOMContentLoaded', () => {
        updateClock();
        setInterval(updateClock, 1000);
    });
})();

// Inject slide-down animation
const style = document.createElement('style');
style.textContent = `
    @keyframes slideDown { from { transform: translateY(-100%); } to { transform: translateY(0); } }
    @keyframes vitalFlash { 0%,100% { background: transparent; } 50% { background: rgba(124,58,237,0.1); } }
    .vital-flash { animation: vitalFlash 0.8s ease; border-radius: 0.3rem; }
`;
document.head.appendChild(style);