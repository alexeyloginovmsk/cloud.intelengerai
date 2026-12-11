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
    toggle.addEventListener("click", sync);
  }
})();
