document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initMobileNav();
  initDropdown('theme-menu-trigger', 'theme-menu');
  initDropdown('user-menu-trigger', 'user-menu');
});

function initTheme() {
  const setTheme = (theme) => {
    const root = document.documentElement;
    const resolved =
      theme === 'auto'
        ? window.matchMedia('(prefers-color-scheme: dark)').matches
          ? 'dark'
          : 'light'
        : theme;

    root.classList.toggle('dark', resolved === 'dark');
    root.dataset.theme = theme;
    localStorage.setItem('theme', theme);

    document.querySelectorAll('[data-theme-value]').forEach((button) => {
      button.classList.toggle('dropdown-item-active', button.dataset.themeValue === theme);
    });
  };

  document.querySelectorAll('[data-theme-value]').forEach((button) => {
    button.addEventListener('click', () => setTheme(button.dataset.themeValue));
  });

  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
    if ((localStorage.getItem('theme') || 'auto') === 'auto') setTheme('auto');
  });

  setTheme(localStorage.getItem('theme') || 'auto');
}

function initMobileNav() {
  const toggle = document.getElementById('navbar-toggle');
  const menu = document.getElementById('navbar-menu');
  if (!toggle || !menu) return;

  toggle.addEventListener('click', () => {
    const expanded = toggle.getAttribute('aria-expanded') === 'true';
    toggle.setAttribute('aria-expanded', String(!expanded));
    menu.classList.toggle('hidden', expanded);
  });
}

function initDropdown(triggerId, menuId) {
  const trigger = document.getElementById(triggerId);
  const menu = document.getElementById(menuId);
  if (!trigger || !menu) return;

  const close = () => {
    trigger.setAttribute('aria-expanded', 'false');
    menu.classList.add('hidden');
  };

  trigger.addEventListener('click', (event) => {
    event.preventDefault();
    event.stopPropagation();
    const expanded = trigger.getAttribute('aria-expanded') === 'true';
    // Close sibling header dropdowns before toggling this one
    document.querySelectorAll('[aria-haspopup="true"][aria-expanded="true"]').forEach((openTrigger) => {
      if (openTrigger === trigger) return;
      openTrigger.setAttribute('aria-expanded', 'false');
      const openMenuId = openTrigger.id.replace('-trigger', '');
      document.getElementById(openMenuId)?.classList.add('hidden');
    });
    trigger.setAttribute('aria-expanded', String(!expanded));
    menu.classList.toggle('hidden', expanded);
  });

  document.addEventListener('click', (event) => {
    if (!trigger.contains(event.target) && !menu.contains(event.target)) {
      close();
    }
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') close();
  });
}
