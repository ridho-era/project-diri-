(() => {
    const sidebar = document.getElementById('role-sidebar');
    const overlay = document.querySelector('.role-sidebar-overlay');
    const toggle = document.querySelector('[data-role-sidebar-toggle]');
    const closers = document.querySelectorAll('[data-role-sidebar-close]');
    if (!sidebar || !toggle || !overlay) return;

    const open = () => {
        sidebar.classList.add('is-open');
        overlay.hidden = false;
        requestAnimationFrame(() => overlay.classList.add('is-visible'));
        toggle.setAttribute('aria-expanded', 'true');
        document.body.classList.add('role-sidebar-open');
    };
    const close = () => {
        sidebar.classList.remove('is-open');
        overlay.classList.remove('is-visible');
        toggle.setAttribute('aria-expanded', 'false');
        document.body.classList.remove('role-sidebar-open');
        window.setTimeout(() => { overlay.hidden = true; }, 220);
    };
    toggle.addEventListener('click', () => sidebar.classList.contains('is-open') ? close() : open());
    closers.forEach(button => button.addEventListener('click', close));
    overlay.addEventListener('click', close);
    document.addEventListener('keydown', event => {
        if (event.key === 'Escape' && sidebar.classList.contains('is-open')) close();
    });
    window.addEventListener('resize', () => {
        if (window.innerWidth > 991 && sidebar.classList.contains('is-open')) close();
    });
})();
