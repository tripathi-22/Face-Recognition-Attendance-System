// students.js
document.getElementById("toggleBtn").addEventListener("click", toggleSidebar);

async function loadStudents() {
    try {
        const data = await apiGet("/students");
        // backend might return list; handle shape
        const list = Array.isArray(data) ? data : (data.students || []);
        const tbody = document.getElementById("studentsList");
        tbody.innerHTML = "";
        list.forEach(s => {
            tbody.innerHTML += `
                <tr class="border-t border-gray-700">
                  <td class="p-2">${s.student_id}</td>
                  <td class="p-2">${s.name}</td>
                  <td class="p-2">${s.roll_no || ""}</td>
                  <td class="p-2">${s.class_name || ""}</td>
                </tr>
            `;
        });
    } catch (e) {
        console.error("loadStudents:", e);
    }
}

document.getElementById("addStudentForm").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const payload = {
        student_id: document.getElementById("stu_id").value.trim(),
        name: document.getElementById("stu_name").value.trim(),
        roll_no: document.getElementById("stu_roll").value.trim(),
        class_name: document.getElementById("stu_class").value.trim(),
    };
    try {
        const res = await apiPost("/students/", payload);
        document.getElementById("stuMsg").innerText = "Added ✓";
        setTimeout(()=> document.getElementById("stuMsg").innerText = "", 2500);
        document.getElementById("addStudentForm").reset();
        loadStudents();
    } catch (e) {
        document.getElementById("stuMsg").innerText = "Error: " + e.message;
    }
});

function toggleSidebar(){
    const s = document.getElementById("sidebar");
    s.classList.toggle("sidebar-collapsed");
    s.classList.toggle("sidebar-expanded");
}

window.onload = loadStudents;