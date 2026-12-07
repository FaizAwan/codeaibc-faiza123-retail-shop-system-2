// Contact form: client validation, AJAX submit, inline errors and status.
(function () {
  "use strict";
  const form = document.getElementById("contact-form");
  if (!form) return;
  const status = form.querySelector(".form__status");

  function clearErrors() {
    form.querySelectorAll("[data-error-for]").forEach((p) => { p.hidden = true; p.textContent = ""; });
  }
  function showErrors(errors) {
    Object.keys(errors || {}).forEach((k) => {
      const p = form.querySelector(`[data-error-for="${k}"]`);
      if (p) { p.textContent = errors[k].join(" "); p.hidden = false; }
    });
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearErrors();
    status.textContent = "";
    if (!form.checkValidity()) {
      form.reportValidity();
      return;
    }
    const btn = form.querySelector("button[type='submit']");
    btn.disabled = true;
    const body = new FormData(form);
    try {
      const res = await fetch(form.action, {
        method: "POST",
        body,
        headers: { "X-CSRFToken": window.posApi.csrfToken(), "Accept": "application/json" },
        credentials: "same-origin",
      });
      const data = await res.json();
      if (data.ok) {
        status.textContent = data.message;
        status.className = "form__status form__status--ok";
        form.reset();
      } else {
        showErrors(data.errors);
        status.textContent = data.message || "Something went wrong.";
        status.className = "form__status form__status--error";
      }
    } catch (err) {
      status.textContent = "Network error. Please try again.";
      status.className = "form__status form__status--error";
    } finally {
      btn.disabled = false;
    }
  });
})();