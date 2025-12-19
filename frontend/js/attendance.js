// attendance.js

document.getElementById("toggleBtn").addEventListener("click", toggleSidebar);

async function loadAttendanceByDate(date) {
    try {
        // FIXED endpoint syntax
        const endpoint = date 
            ? `/attendance/daily?date=${date}`
            : "/attendance/today";

        const data = await apiGet(endpoint);
        const tbody = document.getElementById("attendanceRows");
        tbody.innerHTML = "";

        // FIXED (data  [])
        (data || []).forEach(row => {
            tbody.innerHTML += `
              <tr class="border-t border-gray-700 text-center">
                <td class="p-2">${row.student_id}</td>
                <td class="p-2">${row.time}</td>
                <td class="p-2">${row.date}</td>
                <td class="p-2">${row.source || ""}</td>
              </tr>
            `;
        });

    } catch (e) {
        console.error("Error loading attendance:", e);
    }
}

document.getElementById("loadByDate").addEventListener("click", () => {
    const d = document.getElementById("dateInput").value;
    if (!d) return alert("Pick a date");
    loadAttendanceByDate(d);
});

document.getElementById("exportCSV").addEventListener("click", async () => {
    try {
        const data = await apiGet("/attendance/today");
        let csv = "student_id,time,date,source\n";

        (data || []).forEach(r =>
            csv += `${r.student_id},${r.time},${r.date},${r.source || ""}\n`
        );

        const blob = new Blob([csv], { type: "text/csv" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "attendance_today.csv";
        a.click();
        URL.revokeObjectURL(url);

    } catch (e) {
        console.error("CSV Export Error:", e);
    }
});

document.getElementById("startLive").addEventListener("click", async () => {
    try {
        const res = await apiPost("/realtime/start", {});
        alert("Camera starting...");

        console.log(res);
    } catch (e) {
        alert("Error: " + e.message);
        console.error(err);
    }
});
// Auto-load today's attendance on page load
window.onload = () => {
    const today = new Date().toISOString().slice(0, 10);
    document.getElementById("dateInput").value = today;
    loadAttendanceByDate(today);
};

function toggleSidebar() {
    const s = document.getElementById("sidebar");
    s.classList.toggle("sidebar-collapsed");
    s.classList.toggle("sidebar-expanded");
}