document.addEventListener('DOMContentLoaded', () => {
    const el = document.getElementById('stats-content');
    if (el) {
        el.innerHTML = '<p>Total tasks: <strong>loading…</strong></p>';
        fetch('/api/statistics')
            .then(r => r.json())
            .then(data => {
                el.innerHTML = `<p>Total tasks on the board: <strong>${data.count}</strong></p>`;
            })
            .catch(() => {
                el.innerHTML = '<p>Could not load statistics.</p>';
            });
    }
});
