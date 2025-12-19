// frontend/dashboard/app.js
const API_BASE = "http://127.0.0.1:8000/api/v1";
const getApiKey = () => document.getElementById('apiKey').value.trim();

document.getElementById('loadToday').addEventListener('click', async () => {
  const key = getApiKey();
  try {
    const res = await fetch(`${API_BASE}/attendance/today`, {
      headers: { 'x-api-key': key }
    });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    populateTable(data);
  } catch (err) {
    alert("Error: " + err.message);
  }
});

document.getElementById('downloadCSV').addEventListener('click', async () => {
  const key = getApiKey();
  const today = new Date().toISOString().slice(0,10);
  const url = `${API_BASE}/report/daily?date_str=${today}`;
  try {
    const res = await fetch(url, { headers: { 'x-api-key': key }});
    if (!res.ok) throw new Error(await res.text());
    const blob = await res.blob();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `attendance_${today}.csv`;
    a.click();
  } catch(e) {
    alert("Download error: " + e);
  }
});

function populateTable(rows){
  const tbody = document.querySelector('#attendanceTable tbody');
  tbody.innerHTML = '';
  rows.forEach(r => {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${r.student_id}</td><td>${r.time}</td><td>${r.date}</td><td>${r.source}</td>`;
    tbody.appendChild(tr);
  });
}
