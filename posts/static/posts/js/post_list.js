// static/posts/js/post_list.js

document.addEventListener('DOMContentLoaded', () => {
    const grid = document.getElementById('post-grid');
    const newerTrigger = document.getElementById('load-newer-trigger');
    const olderTrigger = document.getElementById('infinite-trigger');

    // Update triggers after htmx swaps
    document.body.addEventListener('htmx:afterSwap', (event) => {
        if (event.detail.target.id === 'post-grid') {
            updateTriggers();
        }
    });

    function updateTriggers() {
        if (!grid) return;

        // Get the newest and oldest post IDs currently in the grid
        const cards = grid.querySelectorAll('.post-card');
        if (cards.length === 0) return;

        const latestPk = cards[0].dataset.postId;           // first card = newest
        const oldestPk = cards[cards.length - 1].dataset.postId;

        // Update "load newer" trigger
        if (newerTrigger) {
            const currentUrl = new URL(newerTrigger.getAttribute('hx-get'), window.location.origin);
            currentUrl.searchParams.set('newer_than', latestPk);
            newerTrigger.setAttribute('hx-get', currentUrl.toString());
        }

        // Update "load older" trigger with next page
        if (olderTrigger) {
            const nextPage = parseInt(grid.dataset.nextPage || '2');
            const baseUrl = "{% url 'posts:post_list' %}";
            let url = `${baseUrl}?page=${nextPage}`;

            // preserve search/category if present
            const params = new URLSearchParams(window.location.search);
            if (params.get('q')) url += `&q=${encodeURIComponent(params.get('q'))}`;
            if (params.get('category')) url += `&category=${encodeURIComponent(params.get('category'))}`;

            olderTrigger.setAttribute('hx-get', url);
            grid.dataset.nextPage = (nextPage + 1).toString();
        }

        // Update data attribute on grid
        grid.dataset.latestPk = latestPk;
    }

    // Initial setup
    updateTriggers();

    // Optional: Prevent duplicate loads (simple guard)
    let isLoadingNewer = false;
    document.body.addEventListener('htmx:beforeRequest', (evt) => {
        if (evt.detail.elt.id === 'load-newer-trigger') {
            if (isLoadingNewer) {
                evt.preventDefault();
            } else {
                isLoadingNewer = true;
                setTimeout(() => { isLoadingNewer = false; }, 1500);
            }
        }
    });
});