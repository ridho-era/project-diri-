(() => {
    const sidebar = document.getElementById('teacher-sidebar');
    const overlay = document.querySelector('.teacher-sidebar-overlay');
    const toggle = document.querySelector('[data-sidebar-toggle]');
    const closers = document.querySelectorAll('[data-sidebar-close]');

    if (!sidebar || !toggle || !overlay) return;

    const openSidebar = () => {
        sidebar.classList.add('is-open');
        overlay.hidden = false;
        requestAnimationFrame(() => overlay.classList.add('is-visible'));
        toggle.setAttribute('aria-expanded', 'true');
        document.body.classList.add('teacher-sidebar-open');
    };

    const closeSidebar = () => {
        sidebar.classList.remove('is-open');
        overlay.classList.remove('is-visible');
        toggle.setAttribute('aria-expanded', 'false');
        document.body.classList.remove('teacher-sidebar-open');
        window.setTimeout(() => { overlay.hidden = true; }, 220);
    };

    toggle.addEventListener('click', () => {
        if (sidebar.classList.contains('is-open')) closeSidebar();
        else openSidebar();
    });
    closers.forEach((button) => button.addEventListener('click', closeSidebar));
    overlay.addEventListener('click', closeSidebar);
    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && sidebar.classList.contains('is-open')) closeSidebar();
    });
    window.addEventListener('resize', () => {
        if (window.innerWidth > 991 && sidebar.classList.contains('is-open')) closeSidebar();
    });

    // Tutup menu aksi setelah memilih tautan agar tidak menutupi tabel.
    document.querySelectorAll('.teacher-action-menu').forEach((menu) => {
        menu.addEventListener('click', (event) => {
            const target = event.target;
            if (target.closest('a') || (target.closest('form') && target.closest('button'))) {
                menu.open = false;
            }
        });
    });
})();
