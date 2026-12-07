// Cash drawer: open session, cash in/out, close with reconciliation result.
(function () {
  "use strict";
  const { api } = window.posApi;
  const openCard = document.getElementById("cash-open");
  const moveCard = document.getElementById("cash-move");
  const openForm = document.getElementById("open-form");
  const moveForm = document.getElementById("move-form");
  const closeForm = document.getElementById("close-form");
  const result = document.getElementById("close-result");

  async function refresh() {
    const r = await api("/api/pos/session/", { silent: true });
    const open = !!(r.ok && r.data && r.data.open);
    openCard.hidden = open;
    moveCard.hidden = !open;
  }

  openForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(openForm);
    const r = await api("/api/pos/session/open/", {
      method: "POST", body: { opening_float: fd.get("opening_float") },
    });
    if (r.ok) refresh();
  });

  moveForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(moveForm);
    const r = await api("/api/pos/session/movement/", {
      method: "POST",
      body: { direction: fd.get("direction"), amount: fd.get("amount"), reason: fd.get("reason") },
    });
    if (r.ok) moveForm.reset();
  });

  closeForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(closeForm);
    const r = await api("/api/pos/session/close/", {
      method: "POST", body: { counted_cash: fd.get("counted_cash") },
    });
    if (r.ok) {
      const v = Number(r.data.variance);
      result.textContent = `Expected PKR ${r.data.expected_cash}, counted PKR ${r.data.counted_cash}, variance PKR ${r.data.variance}` +
        (v !== 0 ? " — please check the difference." : " — balanced.");
      refresh();
    }
  });

  refresh();
})();