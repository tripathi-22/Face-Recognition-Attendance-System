// realtime.js
let pollInterval = null;

document.getElementById("toggleBtn").addEventListener("click", toggleSidebar);
document.getElementById("startPoll").addEventListener("click", startPolling);
document.getElementById("stopPoll").addEventListener("click", stopPolling);
document.getElementById("startLive").onclick = async (e) => {
    e.target.disabled = true;
    e.target.innerText = "Running...";

    const response = await apiPost("/realtime/start");

    if (response.status === "already_running") {
        console.log("Realtime already running.");
    }
};

document.getElementById("stopLive").addEventListener("click", async () => {
    await apiPost("/realtime/stop", {});
    alert("Camera stopped.");
});

async function fetchRecent() {
    try {
        const data = await apiGet("/attendance/today");
        const recent = data || [];
        const rv = recent.slice(0, 8);
        const tbody = document.getElementById("recentList");
        tbody.innerHTML = "";
        rv.forEach(r => {
            tbody.innerHTML += `<tr class="border-t border-gray-700 text-center">
                <td class="p-2">${r.student_id}</td>
                <td class="p-2">${r.time}</td>
                <td class="p-2">${r.date}</td>
            </tr>`;
        });
        if (recent.length > 0) {
            const last = recent[0];
            document.getElementById("lastText").innerText = `${last.student_id}`;
            document.getElementById("lastTime").innerText = `${last.date} ${last.time}`;
        }
    } catch (e) {
        console.error("fetchRecent:", e);
    }
}

function startPolling(){
    if (pollInterval) return;
    fetchRecent();
    pollInterval = setInterval(fetchRecent, 1500);
}

function stopPolling(){
    if (!pollInterval) return;
    clearInterval(pollInterval);
    pollInterval = null;
}

function toggleSidebar(){
    const s = document.getElementById("sidebar");
    s.classList.toggle("sidebar-collapsed");
    s.classList.toggle("sidebar-expanded");
}