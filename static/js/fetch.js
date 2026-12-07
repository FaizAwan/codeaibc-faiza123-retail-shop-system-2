// Shared JSON helper used by every page. All app actions go through here,
// so CSRF handling, error shapes and toasts behave the same everywhere.
(function () {
  "use strict";

  function csrfToken() {
    const m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return m ? decodeURIComponent(m[1]) : "";
  }

  // Shows a toast. Falls back to console when the region is missing.
  function toast(message, kind) {
    const region = document.getElementById("toast-region");
    if (!region) {
      console.log(`[${kind || "info"}] ${message}`);
      return;
    }
    const el = document.createElement("div");
    el.className = `toast toast--${kind || "info"}`;
    el.textContent = message;
    region.appendChild(el);
    setTimeout(() => el.remove(), 4000);
  }

  // Calls the API with JSON and returns { ok, data, errors, message, status }.
  async function api(url, options) {
    const opts = Object.assign(
      { method: "GET", headers: {}, credentials: "same-origin" },
      options || {}
    );
    if (opts.body && typeof opts.body !== "string") {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(opts.body);
    }
    if (opts.method !== "GET") {
      opts.headers["X-CSRFToken"] = csrfToken();
    }
    opts.headers["Accept"] = "application/json";

    let res;
    try {
      res = await fetch(url, opts);
    } catch (networkError) {
      const msg = "Network error. Check your connection and try again.";
      if (!opts.silent) toast(msg, "error");
      return { ok: false, data: null, errors: {}, message: msg, status: 0 };
    }

    let body = {};
    try {
      body = await res.json();
    } catch (parseError) {
      body = { ok: false, data: null, errors: {}, message: "Unexpected server response." };
    }
    const result = Object.assign({ ok: false, data: null, errors: {}, message: "" }, body, {
      status: res.status,
    });

    if (res.status === 402) {
      toast("Your subscription has ended. Please renew.", "warning");
    } else if (res.status === 403) {
      toast("You do not have permission for this action.", "error");
    } else if (!result.ok && !opts.silent && result.message) {
      toast(result.message, "error");
    } else if (result.ok && result.message && !opts.silent && opts.method !== "GET") {
      toast(result.message, "success");
    }
    return result;
  }

  window.posApi = { api, toast, csrfToken };
})();