// Leaflet Map Initialization centered around Delhi-NCR region
const map = L.map('map').setView([28.6139, 77.2090], 11); 
L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '© OpenStreetMap contributors © CARTO'
}).addTo(map);

// Local validation dictionary for rendering markers properly
const hospitals = {
    1: { name: "AIIMS Delhi", lat: 28.5672, lng: 77.2100 },
    2: { name: "Safdarjung Hospital", lat: 28.5665, lng: 77.2066 },
    3: { name: "Noida CHC", lat: 28.5700, lng: 77.3200 }
};

let currentActiveRoutingData = null;
let routeLine = null;
let patientMarker = null;

// Plot initial static hospital pins on the interactive layout
Object.keys(hospitals).forEach(id => {
    const h = hospitals[id];
    L.marker([h.lat, h.lng]).addTo(map).bindPopup(`<b>${h.name}</b><br>Hospital ID: ${id}`);
});

// Automatic GPS detection pipeline
function autoDetectPatientLocation() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            (position) => {
                const lat = position.coords.latitude;
                const lng = position.coords.longitude;
                
                document.getElementById('patient_x').value = lat.toFixed(4);
                document.getElementById('patient_y').value = lng.toFixed(4);
                document.getElementById('location_status_text').innerHTML = `✅ GPS Tracker Active / जीपीएस चालू hai`;
                
                if(patientMarker) map.removeLayer(patientMarker);
                patientMarker = L.marker([lat, lng]).addTo(map).bindPopup("<b>Your Live Location</b>").openPopup();
                map.setView([lat, lng], 12);
            },
            (error) => {
                document.getElementById('location_status_text').innerHTML = `⚠️ Click on Map / मैप पर क्लिक करें`;
            }
        );
    }
}
window.onload = autoDetectPatientLocation;

// Manual fallback map clicking coordinates capturer
map.on('click', function(e) {
    const lat = e.latlng.lat;
    const lng = e.latlng.lng;
    
    document.getElementById('patient_x').value = lat.toFixed(4);
    document.getElementById('patient_y').value = lng.toFixed(4);
    document.getElementById('location_status_text').innerHTML = `🎯 Spot Set: [${lat.toFixed(2)}, ${lng.toFixed(2)}]`;
    
    if(patientMarker) map.removeLayer(patientMarker);
    patientMarker = L.marker([lat, lng]).addTo(map).bindPopup("<b>Patient Location</b>").openPopup();
});

// Primary calculation orchestrator 
async function checkEmergencyRouting() {
    if(routeLine) map.removeLayer(routeLine);

    const payload = {
        hospital_id: parseInt(document.getElementById('hospital_id').value),
        month: parseInt(document.getElementById('month').value),
        is_monsoon: parseInt(document.getElementById('is_monsoon').value),
        is_heatwave: parseInt(document.getElementById('is_heatwave').value),
        patient_x: parseFloat(document.getElementById('patient_x').value),
        patient_y: parseFloat(document.getElementById('patient_y').value)
    };

    try {
        const response = await fetch('http://127.0.0.1:8000/predict-and-route', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await response.json();
        currentActiveRoutingData = { payload, data };

        if (data.action === "DIVERT_TRIGGERED") {
            const container = document.getElementById('alternative_options_container');
            container.innerHTML = ""; 
            
            data.alternatives.forEach((hospital, index) => {
                const optionHtml = `
                    <button onclick="handleRouteSelection(${hospital.hospital_id}, '${hospital.google_maps_url}', '${hospital.name}')" class="w-full text-left bg-gray-950 hover:bg-emerald-950/30 border border-gray-800 hover:border-emerald-500 p-3 rounded-lg transition duration-150 group">
                        <span class="text-xs text-emerald-500 font-semibold block">OPTION ${String.fromCharCode(65 + index)}</span>
                        <div class="flex justify-between items-center">
                            <span class="font-bold text-gray-200 group-hover:text-emerald-400">${hospital.name}</span>
                            <span class="text-xs bg-gray-900 border border-gray-800 px-2 py-0.5 rounded text-gray-400">${hospital.distance_km} km</span>
                        </div>
                        <span class="text-xs text-gray-500 block pt-1">Load: ${hospital.predicted_load}% | Click to dispatch</span>
                    </button>
                `;
                container.innerHTML += optionHtml;
            });
            
            document.getElementById('attendant_modal').classList.remove('hidden');
        } else {
            document.getElementById('success_modal_msg').innerHTML = `
                <p> Beds are available at <b>${data.requested_hospital}</b> (Predicted Load: ${data.predicted_occupancy_load}). Proceed safely!</p>
            `;
            document.getElementById('success_modal').classList.remove('hidden');
            drawMapNavigationLine(payload.patient_x, payload.patient_y, hospitals[payload.hospital_id].lat, hospitals[payload.hospital_id].lng, '#10b981');
        }
    } catch (error) {
        document.getElementById('status_log').innerText = "ERROR: Core pipeline communication failed.";
    }
}

// Success handler routing dispatch switch
function closeSuccessModal() {
    document.getElementById('success_modal').classList.add('hidden');
    const { data } = currentActiveRoutingData;
    document.getElementById('status_log').innerHTML = `PROCEED CLEAR: Route mapped.`;
    
    // ✅ FIX: Extracting clean and verified universal tracking redirection string directly
    if (data.google_maps_url) {
        window.open(data.google_maps_url, '_blank');
    }
}

// Alternative selection handler dispatch switch
function handleRouteSelection(hospitalId, mapsUrl, hospitalName) {
    document.getElementById('attendant_modal').classList.add('hidden');
    
    const pLat = parseFloat(document.getElementById('patient_x').value);
    const pLng = parseFloat(document.getElementById('patient_y').value);
    const destination = hospitals[hospitalId];

    if(routeLine) map.removeLayer(routeLine);
    if (destination) {
        drawMapNavigationLine(pLat, pLng, destination.lat, destination.lng, '#34d399');
    }
    
    document.getElementById('status_log').innerText = `Redirecting to backup facility: ${hospitalName}...`;
    
    //  FIX: Triggers immediate window redirection using official clean string payload
    window.open(mapsUrl, '_blank');
}

function drawMapNavigationLine(pLat, pLng, hLat, hLng, hexColor) {
    const pathPoints = [[pLat, pLng], [hLat, hLng]];
    routeLine = L.polyline(pathPoints, { color: hexColor, weight: 6, dashArray: '10, 10' }).addTo(map);
    map.fitBounds(routeLine.getBounds(), { padding: [50, 50] });
}