async function loadWeekly() {
    try {
        const data = await apiGet("/report/weekly");

        if (!data || data.length === 0) {
            console.warn("No weekly data");
            return;
        }

        const labels = data.map(row => row.date);
        const counts = data.map(row => row.count);

        const ctx = document.getElementById("weeklyChart").getContext("2d");

        new Chart(ctx, {
            type: "line",
            data: {
                labels,
                datasets: [{
                    label: "Attendance Count",
                    data: counts,
                    borderColor: "#4ade80",
                    backgroundColor: "rgba(74, 222, 128, .3)",
                    borderWidth: 2,
                    tension: .3
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });

    } catch (error) {
        console.error("Error loading weekly report:", error);
    }
}

async function loadTopStudents() {
    try {
        const data = await apiGet("/report/top");

        if (!data || data.length === 0) {
            console.warn("No top students data");
            return;
        }

        const labels = data.map(row => `${row.student_id} (${row.name})`);
        const counts = data.map(row => row.attendance_count);

        const ctx = document.getElementById("topChart").getContext("2d");

        new Chart(ctx, {
            type: "bar",
            data: {
                labels,
                datasets: [{
                    label: "Total Attendance",
                    data: counts,
                    backgroundColor: "#60a5fa",
                    borderColor: "#1d4ed8",
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });

    } catch (error) {
        console.error("Error loading top students report:", error);
    }
}

window.onload = () => {
    loadWeekly();
    loadTopStudents();
};
