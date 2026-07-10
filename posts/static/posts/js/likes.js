function getCookie(name) {
    let cookieValue = null;

    if (document.cookie && document.cookie !== "") {
        const cookies = document.cookie.split(";");

        for (let cookie of cookies) {
            cookie = cookie.trim();

            if (cookie.startsWith(name + "=")) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }

    return cookieValue;
}

document.addEventListener("click", async function (e) {

    const button = e.target.closest(".like-btn");
    if (!button) return;

    const heart = button.querySelector(".heart");
    const counter = button.parentElement.querySelector(".like-count");

    const postId = button.dataset.postId;
    const wasLiked = button.dataset.liked === "true";

    // Optimistic update
    button.dataset.liked = (!wasLiked).toString();
    heart.classList.toggle("text-red-600");
    counter.textContent = Number(counter.textContent) + (wasLiked ? -1 : 1);

    try {

        const response = await fetch(`/posts/${postId}/like/`, {
            method: "POST",
            headers: {
                "X-CSRFToken": getCookie("csrftoken"),
            },
        });

        if (!response.ok) throw new Error();

        const data = await response.json();

        button.dataset.liked = data.liked;
        counter.textContent = data.likes;
        heart.classList.toggle("text-red-600", data.liked);

    } catch (err) {

        // Revert if request fails
        button.dataset.liked = wasLiked;
        heart.classList.toggle("text-red-600", wasLiked);
        counter.textContent = Number(counter.textContent) + (wasLiked ? 1 : -1);

        console.error(err);
    }
});