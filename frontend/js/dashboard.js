
let monthlyChartInstance = null;
let categoryChartInstance = null;

function formatCurrency(value) {
    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 2
    }).format(value || 0);
}

async function loadDashboard() {
    const loading = document.getElementById("loading");
    const error = document.getElementById("error-message");

    loading.classList.remove("d-none");
    error.classList.add("d-none");

    try {
        const data = await fetchSummary();

        document.getElementById("total-income").textContent =
            formatCurrency(data.total_income);

        document.getElementById("total-expenses").textContent =
            formatCurrency(data.total_expenses);

        document.getElementById("total-balance").textContent =
            formatCurrency(data.balance);

        document.getElementById("total-transactions").textContent =
            data.total_transactions;

        renderMonthlyChart(data.monthly_summary || []);
        renderCategoryChart(data.category_breakdown || []);

    } catch (err) {
        error.textContent = err.message;
        error.classList.remove("d-none");
    } finally {
        loading.classList.add("d-none");
    }
}

function renderMonthlyChart(monthlyData) {
    const context = document.getElementById("monthlyChart");

    if (monthlyChartInstance) {
        monthlyChartInstance.destroy();
    }

    monthlyChartInstance = new Chart(context, {
        type: "bar",
        data: {
            labels: monthlyData.map(item => item.month),
            datasets: [
                {
                    label: "Income",
                    data: monthlyData.map(item => item.income),
                    backgroundColor: "#16a34a"
                },
                {
                    label: "Expenses",
                    data: monthlyData.map(item => item.expenses),
                    backgroundColor: "#dc2626"
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true
        }
    });
}

function renderCategoryChart(categoryData) {
    const context = document.getElementById("categoryChart");

    if (categoryChartInstance) {
        categoryChartInstance.destroy();
    }

    categoryChartInstance = new Chart(context, {
        type: "doughnut",
        data: {
            labels: categoryData.map(item => item.category),
            datasets: [{
                data: categoryData.map(item => item.amount),
                backgroundColor: [
                    "#3152a0", "#16a34a", "#f59e0b",
                    "#dc2626", "#9333ea", "#0891b2",
                    "#64748b", "#db2777"
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true
        }
    });
}
