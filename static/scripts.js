// scripts.js - Sensor data polling for HEPA monitor
// polls /data endpoint every 2 seconds

function fetchSensorData() {
    var xhr = new XMLHttpRequest();
    xhr.open('GET', '/data', true);
    xhr.onload = function() {
        if (xhr.status === 200) {
            var data = JSON.parse(xhr.responseText);
            // console.log("data received", data);
            updateDisplay(data);
        }
    };
    xhr.onerror = function() {
        console.log("Error fetching sensor data");
    };
    xhr.send();
}

function updateDisplay(data) {
    let el;
    el = document.getElementById('temp-value');
    if (el) el.textContent = data.temp.toFixed(1);
    el = document.getElementById('humidity-value');
    if (el) el.textContent = data.humidity.toFixed(1);
    el = document.getElementById('pressure-value');
    if (el) el.textContent = data.pressure.toFixed(1);
    el = document.getElementById('diff-pressure-value');
    if (el) el.textContent = data.diff_pressure.toFixed(2);
    el = document.getElementById('airflow-value');
    if (el) el.textContent = data.airflow.toFixed(2);

    // update color indicators based on thresholds
    setIndicator('temp-indicator',
        data.temp >= 35 ? 'red' : data.temp >= 25 ? 'yellow' : 'green');
    setIndicator('humidity-indicator',
        data.humidity >= 80 ? 'red' : data.humidity >= 60 ? 'yellow' : 'green');
    setIndicator('airflow-indicator',
        data.airflow < 0.5 ? 'red' : data.airflow < 2 ? 'yellow' : 'green');

    // update timestamp
    var updateEl = document.getElementById('last-update');
    if (updateEl && data.last_update) {
        updateEl.textContent = data.last_update;
    }
}

function setIndicator(id, color) {
    var el = document.getElementById(id);
    if (el) el.className = 'indicator ' + color;
}

// start polling
setInterval(fetchSensorData, 2000);
fetchSensorData();
