document.querySelectorAll("[data-tab]").forEach(button => {
  button.addEventListener("click", () => {
    button.closest(".segments").dataset.active = button.dataset.tab;
    document.querySelectorAll("[data-tab]").forEach(tab => {
      const active = tab === button;
      tab.classList.toggle("selected", active);
      tab.setAttribute("aria-pressed", String(active));
      document.getElementById(tab.dataset.tab).hidden = !active;
    });
  });
});
