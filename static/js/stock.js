// Stock page: movement history (owner) and stock-in form.
(function () {
  "use strict";
  const { api, toast } = window.posApi;
  const list = document.getElementById("movement-list");
  const form = document.getElementById("stock-form");

  async function loadMovements() {
    const r = await api("/api/stock/movements/", { silent: true });
    list.innerHTML = "";
    if (!r.ok) { list.innerHTML = "<li>Stock history is for owners only.</li>"; return; }
    r.data.items.forEach((m) => {
      const li = document.createElement("li");
      li.textContent = `${m.at.slice(0, 16)} · ${m.product} · ${m.change > 0 ? "+" : ""}${m.change} · ${m.kind} · ${m.reason}`;
      list.appendChild(li);
    });
  }

  if (form) {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const fd = new FormData(form);
      const body = {
        product_id: Number(fd.get("product_id")),
        quantity: Number(fd.get("quantity")),
        reason: String(fd.get("reason") || ""),
      };
      const r = await api("/api/stock/in/", { method: "POST", body });
      if (r.ok) { form.reset(); loadMovements(); }
    });
  }
  loadMovements();
})();