const socket = io();

socket.on('connect', () => {
    console.log('Connected to server');
    socket.emit('join_dashboard', {});
    document.body.classList.add('socket-connected');
});

socket.on('disconnect', () => {
    console.log('Disconnected from server');
    document.body.classList.remove('socket-connected');
});

socket.on('gps_update', (data) => {
    // Dispatch custom event for decoupling
    const event = new CustomEvent('bus_update', { detail: data });
    document.dispatchEvent(event);
});

socket.on('new_message', (data) => {
    const event = new CustomEvent('message_received', { detail: data });
    document.dispatchEvent(event);
});
