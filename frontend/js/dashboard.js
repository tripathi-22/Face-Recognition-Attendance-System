// Load dashboard data
window.onload = async () => {
    loadTotals();
    loadRecentAttendance();
};

async function loadTotals() {
    const students = await apiGet("/students");
    const today = await apiGet("/attendance/today");

    document.getElementById("totalStudents").innerText = students.count || students.length;
    document.getElementById("todaysAttendance").innerText = today.length;
}

async function loadRecentAttendance() {
    const today = await apiGet("/attendance/today");

    const tbody = document.getElementById("recentAttendance");
    tbody.innerHTML = "";

    today.slice(0, 6).forEach(item => {
        tbody.innerHTML += `
            <tr class="text-center border-t border-gray-700">
                <td class="p-3">${item.student_id}</td>
                <td class="p-3">${item.time}</td>
                <td class="p-3">${item.date}</td>
            </tr>
        `;
    });
}