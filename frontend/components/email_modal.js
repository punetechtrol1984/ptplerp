(async function () {
    const host = document.getElementById("email-modal-placeholder");
    if (!host) return;
    const res = await fetch("/components/email_modal.html");
    if (!res.ok) return;
    host.innerHTML = await res.text();

    const modal = document.getElementById("emailModal");
    const statusEl = document.getElementById("emailModalStatus");
    const closeBtn = document.getElementById("btnCloseEmailModal");
    if (closeBtn) {
        closeBtn.addEventListener("click", () => {
            if (statusEl) { statusEl.style.display = "none"; statusEl.textContent = ""; }
            modal.style.display = "none";
        });
    }

    let getChecklistPayload = () => ({});
    window.openSharedEmailModal = function ({ subject, body, getPayload }) {
        document.getElementById("emailSubject").value = subject || "CHECK LIST COVER NOTE";
        document.getElementById("emailBody").value = body || "";
        if (statusEl) { statusEl.style.display = "none"; statusEl.textContent = ""; }
        getChecklistPayload = typeof getPayload === "function" ? getPayload : () => ({});
        modal.style.display = "flex";
    };

    document.getElementById("emailForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const btn = document.getElementById("btnSendEmail");
        if (btn.disabled) return;
        btn.disabled = true;
        btn.textContent = "Sending Email...";
        statusEl.style.display = "block";
        statusEl.style.background = "#fef3c7";
        statusEl.style.color = "#92400e";
        statusEl.style.border = "1px solid #fcd34d";
        statusEl.textContent = "Sending email, please wait...";
        try {
            const emailRes = await fetch("/api/send-email", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    to: document.getElementById("emailTo").value.trim(),
                    cc: document.getElementById("emailCc").value.trim(),
                    subject: document.getElementById("emailSubject").value,
                    body: document.getElementById("emailBody").value,
                    checklist: getChecklistPayload(),
                }),
            });
            const data = await emailRes.json();
            if (!emailRes.ok) throw new Error(data.error || "Email failed");
            statusEl.style.background = "#dcfce7";
            statusEl.style.color = "#166534";
            statusEl.style.border = "1px solid #86efac";
            statusEl.textContent = "Email sent successfully!";
            await new Promise(r => setTimeout(r, 1200));
            statusEl.style.display = "none";
            modal.style.display = "none";
            document.getElementById("emailForm").reset();
            if (typeof showToast === "function") showToast(data.message || "Email sent");
        } catch (err) {
            statusEl.style.background = "#fee2e2";
            statusEl.style.color = "#991b1b";
            statusEl.style.border = "1px solid #fca5a5";
            statusEl.textContent = err.message;
            if (typeof showToast === "function") showToast(err.message, true);
        } finally {
            btn.disabled = false;
            btn.textContent = "Send Email";
        }
    });
})();
