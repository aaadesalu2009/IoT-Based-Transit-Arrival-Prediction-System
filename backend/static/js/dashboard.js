// Main Dashboard Logic
// Orchestrates Chat and Maps interactions

document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    loadConversations();
    loadActiveBuses();
});

function checkAuth() {
    const token = localStorage.getItem('token');
    if (!token) {
        window.location.href = '/login';
    }
}

function logout() {
    localStorage.removeItem('token');
    window.location.href = '/login';
}

async function loadConversations() {
    const list = document.getElementById('conversations-list');
    try {
        const res = await fetch('/api/dashboard/conversations');
        const data = await res.json();

        const conversations = data.data || [];

        if (conversations.length === 0) {
            list.innerHTML = '<div style="padding:1rem; color:#666;">No conversations yet</div>';
            return;
        }

        list.innerHTML = conversations.map(c => {
            // Format time safely
            let timeStr = '';
            if (c.last_message_at) {
                const date = new Date(c.last_message_at);
                timeStr = date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
            }

            return `
            <div class="conversation-card" id="conv-${c.conversation_id}" onclick="selectConversation('${c.conversation_id}', '${c.user_phone}')">
                <div style="font-weight:600">${c.user_phone}</div>
                <div class="last-msg" style="font-size:0.9rem; color:#666; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
                   Click to view chat
                </div>
                <div style="display:flex; justify-content:space-between; margin-top:5px; font-size:0.8rem; color:#999;">
                    <span>${timeStr}</span>
                </div>
            </div>
        `}).join('');

    } catch (e) {
        console.error("Error loading conversations:", e);
        list.innerHTML = '<div class="error">Failed to load</div>';
    }
}

function selectConversation(id, userPhone) {
    // Update Header
    document.querySelector('#chat-header-info h2').textContent = userPhone;
    document.querySelector('#chat-header-info .status').textContent = 'Live';

    closeSidebarMobile();

    // Highlight active card
    document.querySelectorAll('.conversation-card').forEach(c => c.classList.remove('active'));
    // (Add logic to find clicked element and add active class)

    // Load messages (function in chat.js)
    loadMessages(id, userPhone);

    // Update global chat state with user phone for sending
    // Need to expose a way to set this in chat.js or shared state
    // For now, let's assume we pass it or store it.
    // Ideally refactor chat.js to be a class or module.
}

async function loadActiveBuses() {
    const list = document.getElementById('bus-list');
    try {
        const res = await fetch('/api/buses/active');
        const data = await res.json();

        if (data.data && data.data.length > 0) {
            list.innerHTML = data.data.map(bus => `
                <div class="bus-card" onclick="focusBus('${bus.device_id}')">
                    <div style="display:flex; align-items:center;">
                        <span class="bus-status"></span>
                        <b>${bus.bus_name || bus.device_id}</b>
                    </div>
                    <div style="font-size:0.9rem; margin-top:5px;">
                        📍 ${bus.current_address || 'Unknown loc'}<br>
                        💨 ${bus.current_speed || 0} km/h
                    </div>
                </div>
            `).join('');

            // Also update map
            data.data.forEach(bus => updateBusMarker(bus));

        } else {
            list.innerHTML = '<div style="padding:1rem; color:#666;">No active buses</div>';
        }
    } catch (e) {
        console.error('Failed to load buses', e);
    }
}

function focusBus(deviceId) {
    // Logic to center map on bus
    if (busMarkers && busMarkers[deviceId]) {
        map.setCenter(busMarkers[deviceId].getPosition());
        map.setZoom(15);
        google.maps.event.trigger(busMarkers[deviceId], 'click');
    }
}

// Listen for updates
document.addEventListener('bus_update', (e) => {
    // Refresh list? Or update specific card?
    // For MVP, just reload list occasionally or update card DOM if ID matches
    // updateBusMarker(e.detail) is already handled in maps.js
});

// UI Actions
function closeConversation() {
    document.querySelector('#chat-header-info h2').textContent = 'Select a conversation';
    document.querySelector('#chat-header-info .status').textContent = 'Waiting for selection';
    document.getElementById('messages-container').innerHTML = '<div class="empty-state"><p>Select a conversation to start chatting</p></div>';

    // Reset state
    if (typeof chatState !== 'undefined') {
        chatState.currentConvId = null;
        chatState.currentPhone = null;
    }

    // Remove active class
    document.querySelectorAll('.conversation-card').forEach(c => c.classList.remove('active'));
}

async function toggleAI() {
    if (!chatState || !chatState.currentConvId) return;

    const btn = document.getElementById('toggle-ai-btn');
    const isCurrentlyOn = btn.textContent.includes('ON');
    const newState = !isCurrentlyOn;

    // Optimistic UI update
    updateAIButton(newState);

    try {
        await fetch(`/api/dashboard/conversation/${chatState.currentConvId}/toggle-ai`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ai_enabled: newState })
        });
    } catch (e) {
        console.error('Failed to toggle AI', e);
        // Revert on failure
        updateAIButton(isCurrentlyOn);
    }
}

function updateAIButton(enabled) {
    const btn = document.getElementById('toggle-ai-btn');
    if (enabled) {
        btn.innerHTML = '🤖 AI: ON';
        btn.classList.remove('off');
    } else {
        btn.innerHTML = '🤖 AI: OFF';
        btn.classList.add('off'); // Add CSS for off state if needed
    }
}

async function sendLocationRequest() {
    if (typeof chatState === 'undefined' || !chatState.currentPhone || !chatState.currentConvId) {
        alert("Please select a conversation first.");
        return;
    }

    const message = "Please share your live location via WhatsApp so I can give you an accurate ETA! 🚌📍";

    // Optimistic append
    appendMessage({
        sender: 'driver',
        message_text: message,
        timestamp: new Date().toISOString()
    });

    try {
        const res = await fetch('/api/whatsapp/send', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                conversation_id: chatState.currentConvId,
                message: message,
                to_phone: chatState.currentPhone
            })
        });

        if (!res.ok) throw new Error("Failed to send");

    } catch (e) {
        console.error('Location request failed', e);
        alert("Failed to send location request. Check server console.");
    }
}

document.addEventListener('message_received', (e) => {
    const msg = e.detail;
    // 1. If this conversation is currently open, append message (handled via chat.js usually, or here)
    // 2. Refresh conversation list to show latest message at top
    loadConversations();

    // Play sound?
});

// Mobile Toggles
function toggleSidebar() {
    document.querySelector('.sidebar').classList.toggle('active');
    // Close info panel if open to prevent overlap
    document.querySelector('.info-panel').classList.remove('active');
}

function toggleInfoPanel() {
    document.querySelector('.info-panel').classList.toggle('active');
    // Close sidebar if open
    document.querySelector('.sidebar').classList.remove('active');
}

// Close sidebar when a conversation is selected on mobile
function closeSidebarMobile() {
    if (window.innerWidth <= 768) {
        document.querySelector('.sidebar').classList.remove('active');
    }
}
