/* =============================================
   MIPT CTF 2026 — Main JavaScript
   ============================================= */

document.addEventListener('DOMContentLoaded', () => {
    initCountdown();
    initHamburgerMenu();
    initSmoothScroll();
    injectBoardLinks();
});

/* ---------- Countdown Timer ---------- */
function initCountdown() {
    const el = document.getElementById('countdown');
    if (!el) return;

    const target = new Date(window.ENV.QUALS_DATE).getTime();
    if (isNaN(target)) return;

    function update() {
        const now = Date.now();
        const diff = target - now;

        if (diff <= 0) {
            el.innerHTML = '<span class="countdown-item"><span class="number" style="font-size:1.4rem">🚀</span><span class="label">Квалификация началась!</span></span>';
            return;
        }

        const d = Math.floor(diff / 86400000);
        const h = Math.floor((diff % 86400000) / 3600000);
        const m = Math.floor((diff % 3600000) / 60000);
        const s = Math.floor((diff % 60000) / 1000);

        el.innerHTML = `
      <div class="countdown-item"><span class="number">${pad(d)}</span><span class="label">дней</span></div>
      <div class="countdown-item"><span class="number">${pad(h)}</span><span class="label">часов</span></div>
      <div class="countdown-item"><span class="number">${pad(m)}</span><span class="label">минут</span></div>
      <div class="countdown-item"><span class="number">${pad(s)}</span><span class="label">секунд</span></div>
    `;
    }

    update();
    setInterval(update, 1000);
}

function pad(n) {
    return String(n).padStart(2, '0');
}

/* ---------- Hamburger Menu ---------- */
function initHamburgerMenu() {
    const btn = document.querySelector('.hamburger');
    const menu = document.querySelector('.nav-links');
    if (!btn || !menu) return;

    btn.addEventListener('click', () => {
        menu.classList.toggle('open');
        btn.setAttribute('aria-expanded', menu.classList.contains('open'));
    });

    // Close on link click
    menu.querySelectorAll('a').forEach(link => {
        link.addEventListener('click', () => menu.classList.remove('open'));
    });
}

/* ---------- Smooth Scroll ---------- */
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', e => {
            const id = anchor.getAttribute('href');
            if (id === '#') return;
            const target = document.querySelector(id);
            if (target) {
                e.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });
}

/* ---------- Inject Board Links ---------- */
function injectBoardLinks() {
    const url = window.ENV.BOARD_URL;
    if (!url || url.includes('${')) return; // not substituted yet
    document.querySelectorAll('[data-board-link]').forEach(el => {
        el.href = url;
    });
}
