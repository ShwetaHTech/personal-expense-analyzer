
const API_BASE = "/api/v1/expenses";

async function fetchSummary() {
    const response = await fetch(`${API_BASE}/summary`);

    if (!response.ok) {
        throw new Error("Unable to load expense summary.");
    }

    return await response.json();
}
