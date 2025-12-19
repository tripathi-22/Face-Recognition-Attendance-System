const API_BASE = "http://127.0.0.1:8000/api/v1";
const API_KEY = "lhfep99928h";

// Generic GET
async function apiGet(endpoint) {
    const res = await fetch(`${API_BASE}${endpoint}`, {
        headers: { "x-api-key": API_KEY }
    });

    if (!res.ok) {
        const txt = await res.text();
        throw new Error(`${res.status} ${txt}`);
    }

    return res.json();
}

// Generic POST
async function apiPost(endpoint, body) {
    const res = await fetch(`${API_BASE}${endpoint}`, {
        method: "POST",
        headers: {
            "x-api-key": API_KEY,
            "Content-Type": "application/json"
        },
        body: JSON.stringify(body)
    });

    if (!res.ok) {
        const txt = await res.text();
        throw new Error(`${res.status} ${txt}`);
    }

    try {
        return await res.json();
    } catch {
        return { status: "ok" };
    }
}