// POS sale screen: barcode scan, search, cart, cash payment, receipt redirect.
(function () {
  "use strict";
  const { api, toast } = window.posApi;

  const state = { cart: [], sessionOpen: false, search: "" };
  const el = {
    barcode: document.getElementById("barcode"),
    search: document.getElementById("pos-search"),
    results: document.getElementById("results"),
    cart: document.getElementById("cart-body"),
    sub: document.getElementById("t-sub"),
    tax: document.getElementById("t-tax"),
    total: document.getElementById("t-total"),
    session: document.getElementById("session-bar"),
    payBtn: document.getElementById("pay-btn"),
    clearBtn: document.getElementById("clear-btn"),
    dialog: document.getElementById("pay-dialog"),
    tendered: document.getElementById("tendered"),
    change: document.getElementById("change"),
    due: document.getElementById("due"),
    method: document.getElementById("pay-method"),
    ref: document.getElementById("pay-ref"),
    payForm: document.getElementById("pay-form"),
    payStatus: document.getElementById("pay-status"),
    confirm: document.getElementById("confirm-pay"),
  };

  const money = (n) => Number(n).toFixed(2);
  const totals = () => {
    let sub = 0, tax = 0;
    state.cart.forEach((l) => {
      const gross = l.price * l.qty;
      sub += gross;
      tax += gross * (l.tax / 100);
    });
    return { sub, tax, total: sub + tax };
  };

  function render() {
    el.cart.innerHTML = "";
    state.cart.forEach((l, i) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td>${l.name}</td>
        <td><button type="button" data-dec="${i}" aria-label="Decrease">−</button>
        ${l.qty}
        <button type="button" data-inc="${i}" aria-label="Increase">+</button></td>
        <td>${money(l.price * l.qty)}</td>`;
      el.cart.appendChild(tr);
    });
    const t = totals();
    el.sub.textContent = money(t.sub);
    el.tax.textContent = money(t.tax);
    el.total.textContent = money(t.total);
    el.payBtn.disabled = state.cart.length === 0 || !state.sessionOpen;
  }

  function addItem(p) {
    if (!p.is_active) return toast("This product is not active.", "error");
    const existing = state.cart.find((l) => l.id === p.id);
    if (existing) existing.qty += 1;
    else state.cart.push({ id: p.id, name: p.name, price: Number(p.sale_price), tax: Number(p.tax_percent), qty: 1 });
    render();
  }

  async function scan(code) {
    const r = await api(`/api/products/barcode/${encodeURIComponent(code)}/`, { silent: true });
    if (r.ok) addItem(r.data);
    else toast("Unknown barcode. Check the code or add the product.", "error");
  }

  async function searchProducts(q) {
    const r = await api(`/api/products/?q=${encodeURIComponent(q)}&per_page=20`, { silent: true });
    el.results.innerHTML = "";
    if (!r.ok) return;
    r.data.items.forEach((p) => {
      const li = document.createElement("li");
      const b = document.createElement("button");
      b.type = "button";
      b.className = "result";
      b.textContent = `${p.name} — PKR ${money(p.sale_price)} (stock ${p.stock_quantity})`;
      b.addEventListener("click", () => addItem(p));
      li.appendChild(b);
      el.results.appendChild(li);
    });
  }

  async function checkSession() {
    const r = await api("/api/pos/session/", { silent: true });
    state.sessionOpen = !!(r.ok && r.data && r.data.open);
    el.session.textContent = state.sessionOpen
      ? "Cash session open"
      : "No open cash session. Open one in Cash drawer before selling.";
    el.session.className = "pos__session " + (state.sessionOpen ? "pos__session--ok" : "pos__session--warn");
    render();
  }

  el.barcode.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      const code = el.barcode.value.trim();
      el.barcode.value = "";
      if (code) scan(code);
    }
  });

  let timer;
  el.search.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(() => searchProducts(el.search.value.trim()), 300);
  });

  el.cart.addEventListener("click", (e) => {
    const inc = e.target.getAttribute("data-inc");
    const dec = e.target.getAttribute("data-dec");
    if (inc !== null) state.cart[Number(inc)].qty += 1;
    if (dec !== null) {
      const l = state.cart[Number(dec)];
      l.qty -= 1;
      if (l.qty <= 0) state.cart.splice(Number(dec), 1);
    }
    if (inc !== null || dec !== null) render();
  });

  el.clearBtn.addEventListener("click", () => { state.cart = []; render(); });

  function openPay() {
    if (!state.cart.length || !state.sessionOpen) return;
    const t = totals();
    el.due.textContent = money(t.total);
    el.tendered.value = money(t.total);
    el.change.textContent = "0.00";
    el.payStatus.textContent = "";
    el.dialog.showModal();
    el.tendered.focus();
  }

  el.payBtn.addEventListener("click", openPay);
  el.tendered.addEventListener("input", () => {
    const due = totals().total;
    el.change.textContent = money(Math.max(0, Number(el.tendered.value || 0) - due));
  });

  el.payForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const t = totals();
    const method = el.method.value;
    const tendered = Number(el.tendered.value || 0);
    if (method === "cash" && tendered < t.total) {
      el.payStatus.textContent = "Tendered amount is less than the total.";
      return;
    }
    el.confirm.disabled = true;
    const payload = {
      cart: state.cart.map((l) => ({ product_id: l.id, quantity: l.qty })),
      payments: [{
        method,
        amount: money(t.total),
        amount_tendered: money(method === "cash" ? tendered : t.total),
        reference: el.ref.value.trim(),
      }],
    };
    const r = await api("/api/sales/create/", { method: "POST", body: payload });
    el.confirm.disabled = false;
    if (r.ok) {
      el.dialog.close();
      state.cart = [];
      render();
      window.location.href = `/app/sales/${r.data.id}/receipt/`;
    } else {
      el.payStatus.textContent = r.message || "Sale failed.";
    }
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "F2") { e.preventDefault(); el.search.focus(); }
    if (e.key === "F9") { e.preventDefault(); openPay(); }
  });

  render();
  checkSession();
  el.barcode.focus();
})();