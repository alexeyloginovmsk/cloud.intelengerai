(() => {
  const shell = document.querySelector(".workspace-v2");
  if (!shell) return;
  const read = (key, fallback) => { try { return localStorage.getItem(key) || fallback; } catch (_) { return fallback; } };
  const save = (key, value) => {
    try { localStorage.setItem(key, value); return true; } catch (_) { return false; }
  };
  const media = matchMedia("(prefers-color-scheme: dark)");
  const themes = ["system", "light", "dark"];
  let theme = read("intelenger.theme", "system");
  if (!themes.includes(theme)) theme = "system";
  const apply = () => { shell.dataset.theme = theme === "system" ? (media.matches ? "dark" : "light") : theme; };
  apply();
  media.addEventListener("change", apply);
  shell.dataset.reduceMotion = String(read("intelenger.motion", "false") === "true");
  function bindProvider() {
    const modal = document.getElementById("provider-dialog");
    if (!modal) return;
    const opener = document.querySelector("[data-provider-open]");
    const segments = modal.querySelector(".provider-segments");
    const radios = Array.from(segments.querySelectorAll("input[type=radio]"));
    const panels = Array.from(modal.querySelectorAll("[data-provider-panel]"));
    const initial = segments.dataset.mode;
    const form = modal.querySelector("form");
    const sync = () => {
      const mode = radios.find(radio => radio.checked)?.value || initial;
      segments.dataset.mode = mode;
      panels.forEach(panel => {
        panel.hidden = panel.dataset.providerPanel !== mode;
        if (panel.tagName === "FIELDSET") panel.disabled = panel.hidden || !form;
      });
    };
    radios.forEach(radio => radio.addEventListener("change", sync));
    opener.addEventListener("click", () => { sync(); modal.showModal(); });
    modal.querySelectorAll("[data-provider-close]").forEach(button => button.addEventListener("click", () => modal.close()));
    modal.addEventListener("click", event => { if (event.target === modal) modal.close(); });
    modal.addEventListener("close", () => {
      form?.reset();
      radios.forEach(radio => { radio.checked = radio.value === initial; });
      const key = modal.querySelector('input[name="api_key"]');
      if (key) key.value = "";
      sync();
      opener.focus();
    });
    sync();
  }
  function bindPreferences() {
  bindProvider();
  const feedback = document.getElementById("preferences-feedback");
  const report = ok => { if (feedback) feedback.textContent = ok ? "Сохранено в этом браузере" : "Применено, но браузер не разрешил сохранение"; };
  const themeChoice = document.getElementById("theme-choice");
  if (themeChoice) {
    themeChoice.value = theme;
    themeChoice.addEventListener("change", () => { theme = themeChoice.value; apply(); report(save("intelenger.theme", theme)); });
  }
  const motion = document.getElementById("motion-choice");
  if (motion) {
    motion.checked = shell.dataset.reduceMotion === "true";
    motion.addEventListener("change", () => { shell.dataset.reduceMotion = String(motion.checked); report(save("intelenger.motion", String(motion.checked))); });
  }
  const compact = document.getElementById("compact-choice");
  const toggle = document.getElementById("sidebar-toggle");
  if (compact && toggle) {
    const sync = () => { compact.checked = shell.classList.contains("collapsed"); };
    sync();
    compact.addEventListener("change", () => { if (compact.checked !== shell.classList.contains("collapsed")) toggle.click(); report(read("intelenger.sidebar", "") === (compact.checked ? "collapsed" : "expanded")); });
    // The modal is refreshed on each open; sync once per rendered panel.
  }
  }
  bindPreferences();
  const dialog = document.getElementById("settings-dialog");
  if (!dialog) return;
  const content = document.getElementById("settings-modal-content");
  const closeButton = document.getElementById("settings-close");
  let previousFocus = null;
  let controller = null;
  let closing = false;
  const openDialog = () => {
    if (!dialog.open) {
      previousFocus = document.activeElement;
      dialog.showModal();
      closeButton.focus();
    }
  };
  const load = async (url) => {
    if (closing) return;
    if (controller) controller.abort();
    const current = new AbortController();
    controller = current;
    openDialog();
    content.setAttribute("aria-busy", "true");
    try {
      const response = await fetch(url, {signal: current.signal, credentials: "same-origin", cache: "no-store"});
      if (!response.ok || response.redirected) throw new Error("Cannot load settings");
      const page = new DOMParser().parseFromString(await response.text(), "text/html");
      const next = page.getElementById("settings-modal-content");
      if (!next || !next.firstElementChild) throw new Error("Missing settings");
      if (current.signal.aborted || !dialog.open) return;
      content.replaceChildren(...Array.from(next.childNodes).map(node => document.importNode(node, true)));
      bindPreferences();
      content.querySelector(".settings-body")?.focus({preventScroll:true});
    } catch (error) {
      if (current.signal.aborted) return;
      const message = document.createElement("p");
      message.className = "settings-load-error";
      message.textContent = "Не удалось открыть настройки. Закройте окно и попробуйте снова.";
      const fallback = document.createElement("a");
      fallback.href = url;
      fallback.textContent = "Открыть настройки напрямую";
      fallback.dataset.settingsFallback = "true";
      content.replaceChildren(message, fallback);
    } finally {
      if (controller === current) content.removeAttribute("aria-busy");
    }
  };
  const close = () => {
    if (!dialog.open || closing) return;
    closing = true;
    controller?.abort();
    dialog.classList.add("is-closing");
    const reduced = shell.dataset.reduceMotion === "true" || matchMedia("(prefers-reduced-motion: reduce)").matches;
    setTimeout(() => { dialog.close(); dialog.classList.remove("is-closing"); closing = false; }, reduced ? 0 : 160);
  };
  closeButton.addEventListener("click", close);
  dialog.addEventListener("cancel", event => { event.preventDefault(); close(); });
  dialog.addEventListener("click", event => { if (event.target === dialog) close(); });
  dialog.addEventListener("close", () => {
    content.replaceChildren();
    content.removeAttribute("aria-busy");
    previousFocus?.focus();
    if (dialog.dataset.initial === "true") {
      const url = new URL(location.href);
      url.pathname = url.pathname.replace(/\/settings\/?$/, "");
      url.searchParams.delete("tab");
      history.replaceState(null, "", url);
      dialog.dataset.initial = "false";
    }
  });
  document.addEventListener("click", event => {
    const link = event.target.closest("a[href]");
    if (!link || link.dataset.settingsFallback || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const url = new URL(link.href, location.href);
    if (url.origin !== location.origin || !/\/(workspace|preview)\/settings\/?$/.test(url.pathname)) return;
    event.preventDefault();
    const command = document.getElementById("command-dialog");
    if (command?.open) command.close();
    load(url.href);
  });
  if (dialog.dataset.initial === "true") openDialog();
})();
