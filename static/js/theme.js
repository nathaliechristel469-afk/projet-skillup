(function () {
    const savedTheme = localStorage.getItem('skillup-theme');
    const systemTheme = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    const theme = savedTheme || systemTheme;

    document.documentElement.dataset.theme = theme;

    function updateButton() {
        const button = document.querySelector('[data-theme-toggle]');
        if (!button) {
            return;
        }

        const darkMode = document.documentElement.dataset.theme === 'dark';
        button.textContent = darkMode ? '☀' : '☾';
        button.setAttribute('aria-label', darkMode ? 'Activer le mode clair' : 'Activer le mode sombre');
        button.setAttribute('title', darkMode ? 'Mode clair' : 'Mode sombre');
    }

    document.addEventListener('DOMContentLoaded', function () {
        updateButton();
        const button = document.querySelector('[data-theme-toggle]');
        if (!button) {
            return;
        }

        button.addEventListener('click', function () {
            const nextTheme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
            document.documentElement.dataset.theme = nextTheme;
            localStorage.setItem('skillup-theme', nextTheme);
            updateButton();
        });
    });
})();
