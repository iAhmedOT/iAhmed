const themeToggle = document.getElementById('theme-toggle');
const themeIcon = themeToggle?.querySelector('.theme-toggle__icon');
const storageKey = 'iAhmed-theme';

const applyTheme = (theme) => {
  document.body.dataset.theme = theme;
  if (themeIcon) {
    themeIcon.textContent = theme === 'light' ? '🌙' : '☀️';
  }
};

const savedTheme = localStorage.getItem(storageKey);
if (savedTheme === 'light' || savedTheme === 'dark') {
  applyTheme(savedTheme);
} else {
  applyTheme('light');
}

themeToggle?.addEventListener('click', () => {
  const nextTheme = document.body.dataset.theme === 'light' ? 'dark' : 'light';
  applyTheme(nextTheme);
  localStorage.setItem(storageKey, nextTheme);
});

const filterButtons = document.querySelectorAll('.filter-chip');
const timelineItems = document.querySelectorAll('.timeline-item');

filterButtons.forEach((button) => {
  button.addEventListener('click', () => {
    const filter = button.dataset.filter;

    filterButtons.forEach((chip) => {
      chip.classList.remove('is-active');
      chip.setAttribute('aria-pressed', 'false');
    });
    button.classList.add('is-active');
    button.setAttribute('aria-pressed', 'true');

    timelineItems.forEach((item) => {
      const tags = item.dataset.tags || '';
      const shouldShow = filter === 'all' || tags.includes(filter);
      item.classList.toggle('is-hidden', !shouldShow);
    });
  });
});
