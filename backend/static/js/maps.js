let map;
let busMarkers = {};

function initMap() {
    // Default to Lagos
    map = new google.maps.Map(document.getElementById('map'), {
        center: { lat: 6.5244, lng: 3.3792 },
        zoom: 12,
        disableDefaultUI: false,
        zoomControl: true,
    });
}

function updateBusMarker(bus) {
    if (!map) return;

    const latLng = new google.maps.LatLng(bus.latitude, bus.longitude);

    if (busMarkers[bus.device_id]) {
        // Update existing marker
        busMarkers[bus.device_id].setPosition(latLng);
        // Could animate here
    } else {
        // Create new marker
        const marker = new google.maps.Marker({
            position: latLng,
            map: map,
            title: bus.device_id,
            icon: {
                path: google.maps.SymbolPath.CIRCLE,
                scale: 8,
                fillColor: '#1976d2',
                fillOpacity: 1,
                strokeWeight: 2,
                strokeColor: '#ffffff',
            }
        });

        // Add info window
        const infoWindow = new google.maps.InfoWindow({
            content: `
                <div style="padding:5px;">
                    <b>${bus.device_id}</b><br>
                    Speed: ${bus.speed || 0} km/h
                </div>
            `
        });

        marker.addListener('click', () => {
            infoWindow.open(map, marker);
        });

        busMarkers[bus.device_id] = marker;
    }
}

// Listen for bus updates
document.addEventListener('bus_update', (e) => {
    updateBusMarker(e.detail);
});

// Initialize map on window load
window.onload = initMap;
