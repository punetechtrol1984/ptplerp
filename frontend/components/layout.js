(async function () {
    const topbarHost = document.getElementById("topbar-placeholder");
    const sidebarHost = document.getElementById("sidebar-placeholder");

    if (topbarHost) {
        const res = await fetch("/components/topbar.html");
        if (res.ok) topbarHost.innerHTML = await res.text();
        const title = topbarHost.getAttribute("data-title");
        const brandEl = document.getElementById("topbarBrand");
        if (title && brandEl) brandEl.textContent = title;
    }

    if (sidebarHost) {
        const res = await fetch("/components/sidebar.html");
        if (res.ok) sidebarHost.innerHTML = await res.text();
        const path = window.location.pathname;
        sidebarHost.querySelectorAll(".nav-tab").forEach(a => {
            if (a.getAttribute("href") === path) a.classList.add("active");
        });
        sidebarHost.querySelectorAll(".nav-toggle").forEach(toggle => {
            toggle.addEventListener("click", () => {
                const target = document.getElementById(toggle.getAttribute("data-target"));
                const arrow = toggle.querySelector(".nav-arrow");
                if (!target) return;
                const isHidden = target.style.display === "none";
                target.style.display = isHidden ? "block" : "none";
                if (arrow) arrow.innerHTML = isHidden ? "&#9662;" : "&#9656;";
            });
        });
    }

    const hamburgerBtn = document.getElementById("hamburgerBtn");
    const sidebarDrawer = document.getElementById("sidebarDrawer");
    const drawerOverlay = document.getElementById("drawerOverlay");
    const btnCloseNav = document.getElementById("btnCloseNav");
    if (hamburgerBtn && sidebarDrawer && drawerOverlay) {
        hamburgerBtn.addEventListener("click", () => {
            sidebarDrawer.classList.add("open");
            drawerOverlay.classList.add("open");
        });
        drawerOverlay.addEventListener("click", () => {
            sidebarDrawer.classList.remove("open");
            drawerOverlay.classList.remove("open");
        });
        if (btnCloseNav) {
            btnCloseNav.addEventListener("click", () => {
                sidebarDrawer.classList.remove("open");
                drawerOverlay.classList.remove("open");
            });
        }
    }

    const userBadge = document.getElementById("userBadge");
    const userMenu = document.getElementById("userMenu");
    if (userBadge && userMenu) {
        userBadge.addEventListener("click", (e) => {
            e.stopPropagation();
            userMenu.style.display = userMenu.style.display === "block" ? "none" : "block";
        });
        document.addEventListener("click", () => { userMenu.style.display = "none"; });
    }

    const userBadgeText = document.getElementById("userBadgeText");
    const cachedUser = sessionStorage.getItem("ptpl_user");
    if (cachedUser && userBadgeText) userBadgeText.textContent = cachedUser;

    fetch("/api/me")
        .then(r => r.json())
        .then(d => {
            if (d.username) {
                if (userBadgeText) userBadgeText.textContent = d.username;
                sessionStorage.setItem("ptpl_user", d.username);
            }
            if (d.administrator) {
                document.querySelectorAll(".admin-only").forEach(el => {
                    if (el.tagName !== "TH" && el.tagName !== "TD") {
                        el.style.display = el.classList.contains("nav-toggle") ? "flex" : "block";
                    }
                });
            }
        })
        .catch(() => {});
})();
