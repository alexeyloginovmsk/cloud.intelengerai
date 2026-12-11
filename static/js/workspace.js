(() => {
  const shell = document.querySelector(".workspace-v2");
  if (!shell) return;
  const toggle = document.getElementById("sidebar-toggle");
  const setCollapsed = value => {
    shell.classList.toggle("collapsed", value);
    toggle.setAttribute("aria-expanded", String(!value));
    toggle.setAttribute("aria-label", value ? "Развернуть навигацию" : "Свернуть навигацию");
  };
  try { setCollapsed(localStorage.getItem("intelenger.sidebar") === "collapsed"); } catch (_) {}
  toggle.addEventListener("click", () => {
    const next = !shell.classList.contains("collapsed");
    setCollapsed(next);
    try { localStorage.setItem("intelenger.sidebar", next ? "collapsed" : "expanded"); } catch (_) {}
  });
  const dialog = document.getElementById("command-dialog");
  const query = document.getElementById("command-query");
  const links = Array.from(dialog.querySelectorAll("[data-command]"));
  let previousFocus;
  const filter = () => {
    const value = query.value.trim().toLocaleLowerCase();
    links.forEach(link => { link.hidden = !link.textContent.toLocaleLowerCase().includes(value); });
    document.getElementById("command-empty").hidden = links.some(link => !link.hidden);
  };
  const open = () => {
    if (dialog.open) return;
    previousFocus = document.activeElement;
    query.value = "";
    filter();
    dialog.showModal();
    query.focus();
  };
  document.querySelectorAll("[data-search]").forEach(button => button.addEventListener("click", open));
  document.getElementById("command-close").addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => previousFocus?.focus());
  dialog.addEventListener("click", event => { if (event.target === dialog) dialog.close(); });
  query.addEventListener("input", filter);
  document.addEventListener("keydown", event => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      if (document.getElementById("settings-dialog")?.open) return;
      event.preventDefault();
      if (dialog.open) dialog.close(); else open();
    }
  });
  dialog.addEventListener("keydown", event => {
    const visible = links.filter(link => !link.hidden);
    const index = visible.indexOf(document.activeElement);
    if (!visible.length) return;
    if (event.key === "ArrowDown" || event.key === "ArrowUp") {
      event.preventDefault();
      const next = event.key === "ArrowDown" ? (index + 1) % visible.length : (index <= 0 ? visible.length - 1 : index - 1);
      visible[next].focus();
    } else if (event.key === "Enter" && document.activeElement === query) {
      event.preventDefault(); visible[0].click();
    }
  });
  const ideaForm = document.getElementById("idea-form");
  if (ideaForm) ideaForm.addEventListener("submit", event => {
    event.preventDefault();
    const data = new FormData(ideaForm);
    const target = new URL(ideaForm.action, location.href);
    target.searchParams.set("format", data.get("format"));
    // Keep prompt out of HTTP URLs, logs and persistent browser storage.
    target.hash = new URLSearchParams({idea: document.getElementById("prompt").value}).toString();
    location.assign(target);
  });
  const prompt = document.getElementById("studio-prompt");
  if (prompt) {
    const mode = new URLSearchParams(location.search).get("format");
    if (["image","text","video"].includes(mode)) document.getElementById("studio-format").value = mode;
    const idea = new URLSearchParams(location.hash.slice(1)).get("idea");
    if (idea !== null) {
      prompt.value = idea.slice(0, 2000);
      history.replaceState(null, "", location.pathname + location.search);
    }
    const count = () => { document.getElementById("prompt-count").textContent = prompt.value.length + " / 2000"; };
    prompt.addEventListener("input", count);
    count();
  }
})();
