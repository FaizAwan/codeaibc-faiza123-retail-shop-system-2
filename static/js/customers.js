// Customers list with AJAX search (debounced).
(function () {
  "use strict";
  const { api } = window.posApi;
  const input = document.getElementById("customer-search");
  const list = document.getElementById("customer-list");

  async function load(q) {
    const r = await api(`/api/customers/?q=${encodeURIComponent(q)}`, { silent: true });
    list.innerHTML = "";
    if (!r.ok) { list.innerHTML = "<li>Could not load customers.</li>"; return; }
    if (!r.data.items.length) { list.innerHTML = "<li>No customers found.</li>"; return; }
    r.data.items.forEach((c) => {
      const li = document.createElement("li");
      li.textContent = `${c.name}${c.phone ? " · " + c.phone : ""}`;
      list.appendChild(li);
    });
  }

  let timer;
  input.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(() => load(input.value.trim()), 300);
  });
  load("");
})();