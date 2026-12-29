const chatState = {
    currentConvId: null,
    currentPhone: null,
    messages: []
};

function renderMessage(msg) {
    const div = document.createElement('div');
    div.className = `message ${msg.sender}`;

    // Format content
    let content = `<div class="content">${msg.message_text}</div>`;
    if (msg.timestamp) {
        const time = new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        content += `<div class="time" style="font-size:0.7rem; color:#666; margin-top:2px;">${time}</div>`;
    }

    div.innerHTML = content;
    return div;
}

function appendMessage(msg) {
    const container = document.getElementById('messages-container');
    const msgEl = renderMessage(msg);
    container.appendChild(msgEl);
    msgEl.scrollIntoView({ behavior: 'smooth', block: 'end' });
}

function scrollToBottom() {
    const container = document.getElementById('messages-container');
    container.scrollTop = container.scrollHeight;
}

async function loadMessages(convId, phone = null) {
    chatState.currentConvId = convId;
    if (phone) chatState.currentPhone = phone;
    const container = document.getElementById('messages-container');
    container.innerHTML = '<div class="loading">Loading messages...</div>';

    try {
        const token = localStorage.getItem('token');
        const res = await fetch(`/api/dashboard/conversation/${convId}/messages`, {
            headers: { 'Authorization': token }
        });
        const data = await res.json();

        container.innerHTML = '';
        if (data.data && data.data.length > 0) {
            data.data.forEach(msg => appendMessage(msg));
        } else {
            container.innerHTML = '<div class="empty-state">No messages yet</div>';
        }
    } catch (e) {
        container.innerHTML = '<div class="error">Failed to load messages</div>';
    }
}

async function sendMessage() {
    const input = document.getElementById('message-input');
    const text = input.value.trim();
    if (!text || !chatState.currentConvId) return;

    // Optimistic append? Or wait for socket? 
    // Wait for socket is safer for consistency but slower UI.
    // Let's optimistic append.
    appendMessage({
        sender: 'driver',
        message_text: text,
        timestamp: new Date().toISOString()
    });

    try {
        await fetch('/api/whatsapp/send', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                conversation_id: chatState.currentConvId,
                message: text,
                to_phone: chatState.currentPhone
            })
        });
        input.value = '';
    } catch (e) {
        console.error('Send failed', e);
        // Show error
    }
}

// Document listener for new messages
document.addEventListener('message_received', (e) => {
    const data = e.detail;
    if (data.conversation_id === chatState.currentConvId) {
        appendMessage(data);
    }
});
