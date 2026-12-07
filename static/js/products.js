// Products list: AJAX search (debounced), pagination, owner delete with confirm.
(function () {
  "use strict";
  const { api, toast } = window.posApi;
  const search = document.getElementById("product-search");
  const tbody = document.querySelector("#products-table tbody");
  const pageLabel = document.getElementById("page-label");
  const state = { page: 1, per: 20, total: 0, q: "" };

  const isOwner = !!document.querySelector("[data-open-product-form]");

  async function load() {
    const url = `/api/products/?q=${encodeURIComponent(state.q)}&page=${state.page}&per_page=${state.per}`;
    const r = await api(url, { silent: true });
    tbody.innerHTML = "";
    if (!r.ok) {
      tbody.innerHTML = `<tr><td colspan="6">Could not load products.</td></tr>`;
      return;
    }
    state.total = r.data.total;
    if (!r.data.items.length) {
      tbody.innerHTML = `<tr><td colspan="6">No products found.</td></tr>`;
    }
    r.data.items.forEach((p) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td>${escapeHtml(p.name)}</td><td>${escapeHtml(p.sku)}</td>
        <td>${escapeHtml(p.barcode || "—")}</td><td>PKR ${p.sale_price}</td>
        <td><span class="badge ${p.is_low_stock ? "badge--pending" : "badge--active"}">${p.stock_quantity}</span></td>
        <td>${isOwner ? `<button type="button" class="btn btn--danger" data-del="${p.id}">Delete</button>` : ""}</td>`;
      tbody.appendChild(tr);
    });
    const pages = Math.max(1, Math.ceil(state.total / state.per));
    pageLabel.textContent = `Page ${state.page} of ${pages}`;
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  let timer;
  search.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(() => { state.q = search.value.trim(); state.page = 1; load(); }, 300);
  });

  document.querySelector("[data-page='prev']").addEventListener("click", () => {
    if (state.page > 1) { state.page -= 1; load(); }
  });
  document.querySelector("[data-page='next']").addEventListener("click", () => {
    if (state.page * state.per < state.total) { state.page += 1; load(); }
  });

  tbody.addEventListener("click", async (e) => {
    const id = e.target.getAttribute("data-del");
    if (!id) return;
    if (!window.confirm("Remove this product? Past sales keep their history.")) return;
    const r = await api(`/api/products/${id}/delete/`, { method: "POST" });
    if (r.ok) load();
  });

  load();
})();