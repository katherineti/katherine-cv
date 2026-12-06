(() => {
  const root = document.documentElement;
  const themeButton = document.querySelector('.theme-toggle');
  const menuButton = document.querySelector('.menu-toggle');
  const navLinks = document.querySelector('.nav-links');
  const year = document.querySelector('#current-year');
  const themeColorMeta = document.querySelector('meta[name="theme-color"]');

  root.classList.add('js-enabled');

  if (year) year.textContent = String(new Date().getFullYear());

const getActiveTheme = () => {
    if (root.dataset.theme) return root.dataset.theme;
    return 'dark';
  };

  const updateThemeButton = () => {
    if (!themeButton) return;
    const nextTheme = getActiveTheme() === 'dark' ? 'light' : 'dark';
    themeButton.setAttribute('aria-label', `Switch to ${nextTheme} theme`);
    themeButton.setAttribute('title', `Switch to ${nextTheme} theme`);
    themeColorMeta?.setAttribute('content', getActiveTheme() === 'dark' ? '#101720' : '#f5f7fa');
  };

  themeButton?.addEventListener('click', () => {
    const nextTheme = getActiveTheme() === 'dark' ? 'light' : 'dark';
    root.dataset.theme = nextTheme;
    try {
      localStorage.setItem('portfolio-theme', nextTheme);
    } catch (_) { /* Theme still works for this page view. */ }
    updateThemeButton();
  });
  updateThemeButton();

  menuButton?.addEventListener('click', () => {
    const isOpen = menuButton.getAttribute('aria-expanded') === 'true';
    menuButton.setAttribute('aria-expanded', String(!isOpen));
    menuButton.setAttribute('aria-label', isOpen ? 'Open navigation menu' : 'Close navigation menu');
    navLinks?.classList.toggle('is-open', !isOpen);
  });

  navLinks?.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => {
      navLinks.classList.remove('is-open');
      menuButton?.setAttribute('aria-expanded', 'false');
      menuButton?.setAttribute('aria-label', 'Open navigation menu');
    });
  });

  const revealItems = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -35px 0px' });
    revealItems.forEach((item) => revealObserver.observe(item));
  } else {
    revealItems.forEach((item) => item.classList.add('is-visible'));
  }

  const sections = document.querySelectorAll('main section[id]');
  if ('IntersectionObserver' in window) {
    const sectionObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const activeLink = navLinks?.querySelector(`a[href="#${entry.target.id}"]`);
        navLinks?.querySelectorAll('a').forEach((link) => link.classList.remove('active'));
        activeLink?.classList.add('active');
      });
    }, { rootMargin: '-35% 0px -55% 0px' });
    sections.forEach((section) => sectionObserver.observe(section));
  }

  const colorScheme = window.matchMedia('(prefers-color-scheme: dark)');
  colorScheme.addEventListener?.('change', () => {
    if (!root.dataset.theme) updateThemeButton();
  });
})();
