
document.addEventListener("DOMContentLoaded", () => {

    loadDashboard();

    document.getElementById("refresh-btn")
        .addEventListener("click", loadDashboard);

    const links = document.querySelectorAll(".sidebar .nav-link");

    links.forEach(link => {
        link.addEventListener("click", event => {
            event.preventDefault();

            links.forEach(item => item.classList.remove("active"));
            link.classList.add("active");

            const page = link.dataset.page;
            const dashboard = document.getElementById("dashboard-page");
            const placeholder = document.getElementById("placeholder-page");

            if (page === "dashboard") {
                dashboard.classList.remove("d-none");
                placeholder.classList.add("d-none");
                document.getElementById("page-title").textContent =
                    "Dashboard Overview";
            } else {
                dashboard.classList.add("d-none");
                placeholder.classList.remove("d-none");

                const title = link.textContent.trim();

                document.getElementById("page-title").textContent = title;
                document.getElementById("placeholder-title").textContent =
                    title;
            }
        });
    });
});
