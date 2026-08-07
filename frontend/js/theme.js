const THEME_KEY = 'bujo-theme';
const THEME_LABEL = {
  light: 'Light☀️',
  dark: 'Dark🌙',
};

function getStoredTheme() {
  try {
    const saved = localStorage.getItem(THEME_KEY);
    return saved === 'light' || saved === 'dark' ? saved : null;
  } catch {
    return null;
  }
}

function getPreferredTheme() {
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;

  document.querySelectorAll('[data-theme-toggle]').forEach((button) => {
    const nextTheme = theme === 'dark' ? 'light' : 'dark';
    button.textContent = THEME_LABEL[nextTheme];
    button.setAttribute('aria-label', `Switch to ${nextTheme} theme`);
    button.setAttribute('aria-pressed', theme === 'dark' ? 'true' : 'false');
  });
}

function setTheme(theme) {
  try {
    localStorage.setItem(THEME_KEY, theme);
  } catch {
    // Theme still applies for the current page when storage is unavailable.
  }

  applyTheme(theme);
}

function toggleTheme() {
  const current = document.documentElement.dataset.theme || getPreferredTheme();
  setTheme(current === 'dark' ? 'light' : 'dark');
}

export function initTheme() {
  applyTheme(getStoredTheme() || getPreferredTheme());

  document.addEventListener('click', (event) => {
    const toggle = event.target.closest('[data-theme-toggle]');
    if (!toggle) return;

    event.preventDefault();
    toggleTheme();
  });
}

if (document.readyState === 'loading') {
  window.addEventListener('DOMContentLoaded', initTheme, { once: true });
} else {
  initTheme();
}
