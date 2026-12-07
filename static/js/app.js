// Global behaviour for the app shell: mobile sidebar toggle.
(function () {
  "use strict";
  const btn = document.querySelector("[data-toggle-sidebar]");
  const sidebar = document.getElementById("sidebar");
  if (btn && sidebar) {
    btn.addEventListener("click", () => {
      const open = sidebar.classList.toggle("sidebar--open");
      btn.setAttribute("aria-expanded", String(open));
    });
  }
  document.querySelectorAll("[data-close-dialog]").forEach((b) => {
    b.addEventListener("click", () => {
      const d = b.closest("dialog");
      if (d) d.close();
    });
  });
})();