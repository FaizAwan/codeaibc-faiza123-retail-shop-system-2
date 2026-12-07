// Owner dashboard: loads KPIs for the chosen date (AJAX, no reload).
(function () {
  "use strict";
  const { api } = window.posApi;
  const dateInput = document.getElementById("dash-date");

  async function load(day) {
    const r = await api(`/api/dashboard/?date=${encodeURIComponent(day)}`, { silent: true });
    if (!r.ok) return;
    Object.keys(r.data).forEach((k) => {
      const el = document.querySelector(`[data-kpi="${k}"]`);
      if (el) el.textContent = k.endsWith("count") ? r.data[k] : `PKR ${r.data[k]}`;
    });
  }

  const today = new Date().toISOString().slice(0, 10);
  dateInput.value = today;
  dateInput.addEventListener("change", () => load(dateInput.value));
  load(today);
})();