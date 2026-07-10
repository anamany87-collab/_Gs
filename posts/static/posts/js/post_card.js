// ====================== SMART REFRESH + INFINITE SCROLL ======================

let lastScrollTop = 0;
let isRefreshing = false;

async function refreshFeed() {
    if (isRefreshing) return;
    isRefreshing = true;

    const grid = document.getElementById('post-grid');
    if (!grid) {
        isRefreshing = false;
        return;
    }

    // Collect all currently loaded post IDs
    const existingIds = new Set();
    grid.querySelectorAll('[data-post-id]').forEach(el => {
        existingIds.add(parseInt(el.dataset.postId));
    });

    // Toast
    const toast = document.createElement('div');
    toast.className = 'fixed top-4 left-1/2 -translate-x-1/2 bg-blue-600 text-white px-5 py-2 rounded-full text-sm shadow-lg z-[70] flex items-center gap-2';
    toast.innerHTML = `
        <svg class="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
        </svg>
        <span>Refreshing latest news...</span>
    `;
    document.body.appendChild(toast);

    try {
        // Build URL that keeps current filters (q, category) but goes to page 1
        const currentUrl = new URL(window.location.href);
        currentUrl.searchParams.delete('page');
        const refreshUrl = currentUrl.pathname + currentUrl.search;

        const response = await fetch(refreshUrl, {
            headers: { 'HX-Request': 'true' }
        });

        if (!response.ok) throw new Error('Failed to fetch');

        const html = await response.text();
        const parser = new DOMParser();
        const doc = parser.parseFromString(html, 'text/html');
        const newCards = doc.querySelectorAll('[data-post-id]');

        let inserted = 0;
        const newToPrepend = [];

        for (let card of newCards) {
            const id = parseInt(card.dataset.postId);
            if (!existingIds.has(id)) {
                newToPrepend.push(card);
            } else {
                break; // stop once we reach already-loaded posts
            }
        }

        // Prepend new posts (newest first)
        for (let i = newToPrepend.length - 1; i >= 0; i--) {
            const clone = newToPrepend[i].cloneNode(true);
            grid.insertBefore(clone, grid.firstChild);
            inserted++;
        }

        if (inserted > 0) {
            toast.innerHTML = `<span class="font-semibold">${inserted} new story${inserted > 1 ? 's' : ''} loaded ✨</span>`;
            setTimeout(() => toast.remove(), 2200);
        } else {
            toast.innerHTML = `<span>You're up to date!</span>`;
            setTimeout(() => toast.remove(), 1400);
        }

    } catch (err) {
        console.error(err);
        toast.innerHTML = `<span>Refresh failed. Try again.</span>`;
        setTimeout(() => toast.remove(), 2000);
    } finally {
        isRefreshing = false;
    }
}

// Scroll up near top → Smart Refresh (pull-to-refresh style)
window.addEventListener('scroll', function () {
    const scrollTop = window.pageYOffset || document.documentElement.scrollTop;

    if (scrollTop < 80 && lastScrollTop > scrollTop) {
        refreshFeed();
    }

    lastScrollTop = Math.max(0, scrollTop);
}, { passive: true });


// ====================== Your existing code below (keep unchanged) ======================

// Open modal + load comments via HTMX
function openCommentsModal(postId, postTitle) {
    // ... your existing modal code stays here ...
}

// Close modal
function closeCommentsModal() {
    // ... your existing code stays here ...
}

// Like button animation
document.addEventListener('click', function (e) {
    const btn = e.target.closest('.like-btn');
    if (!btn) return;

    const svg = btn.querySelector('svg');
    if (!svg) return;

    svg.style.transition = 'transform 0.25s cubic-bezier(0.34,1.56,0.64,1), opacity 0.15s ease';
    svg.style.transform = 'scale(1.4)';
    svg.style.opacity = '0.2';

    setTimeout(() => {
        svg.style.transform = 'scale(1)';
        svg.style.opacity = '1';
    }, 250);
});