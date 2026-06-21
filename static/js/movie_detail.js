// movie_detail.js
document.addEventListener("DOMContentLoaded", () => {
    const tokenInput = document.querySelector("[name=csrfmiddlewaretoken]");
    const csrfToken = tokenInput ? tokenInput.value : "";

    // ====== Функция показа всплывающих уведомлений ======
    function showToast(text, type = "info") {
        const container = document.querySelector("#toast-container");
        if (!container) return;

        const alert = document.createElement("div");
        alert.className = `alert alert-${type} app-toast`;
        alert.setAttribute("role", "alert");
        alert.textContent = text;

        container.prepend(alert);

        setTimeout(() => {
            alert.classList.add("is-hiding");
            setTimeout(() => alert.remove(), 300);
        }, 2500);
    }

    // ====== Watchlist кнопка ======
    const watchlistBtn = document.querySelector("#watchlist-btn");
    if (watchlistBtn) {
        watchlistBtn.addEventListener("click", async () => {
            const inWatchlist = watchlistBtn.dataset.inWatchlist === "true";
            const url = inWatchlist ? watchlistBtn.dataset.removeUrl : watchlistBtn.dataset.url;

            try {
                const resp = await fetch(url, {
                    method: "POST",
                    headers: {
                        "X-CSRFToken": csrfToken,
                        "X-Requested-With": "XMLHttpRequest"
                    }
                });
                const data = await resp.json();

                if (data.success) {
                    // Обновляем состояние кнопки
                    watchlistBtn.dataset.inWatchlist = data.in_watchlist ? "true" : "false";
                    watchlistBtn.textContent = data.in_watchlist ? 'Удалить из "Смотреть позже"' : 'Добавить в "Смотреть позже"';
                    watchlistBtn.className = `btn ${data.in_watchlist ? "btn-outline-danger" : "btn-warning"}`;

                    // Показываем все сообщения
                    if (data.messages && Array.isArray(data.messages)) {
                        data.messages.forEach(msg => showToast(msg, "info"));
                    } else if (data.message) {
                        showToast(data.message, "info");
                    }
                }
            } catch (err) {
                showToast("Ошибка при обновлении watchlist.", "danger");
            }
        });
    }

    // ====== Форма добавления рецензии ======
    const reviewForm = document.querySelector("#review-form");
    const reviewsContainer = document.querySelector("#reviews-container");

    if (reviewForm) {
        reviewForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            const formData = new FormData(reviewForm);

            try {
                const resp = await fetch(reviewForm.action, {
                    method: "POST",
                    headers: {
                        "X-CSRFToken": csrfToken,
                        "X-Requested-With": "XMLHttpRequest"
                    },
                    body: formData
                });

                const data = await resp.json();

                if (data.success) {
                    // Убираем надпись "Пока ничего нет", если есть
                    const noReviews = document.querySelector("#no-reviews");
                    if (noReviews) noReviews.remove();

                    // Форматирование даты
                    const createdAt = new Date(data.review.created_at);
                    const formattedDate = createdAt.toLocaleString("ru-RU", {
                        year: "numeric",
                        month: "2-digit",
                        day: "2-digit",
                        hour: "2-digit",
                        minute: "2-digit",
                        hour12: false,
                        timeZone: "Europe/Moscow"
                    }).replace(/, /, " ").replace(/\./g, ".");

                    // HTML новой рецензии с аватаркой и ссылкой на профиль
                    const reviewHTML = `
                    <div class="card app-card mb-3">
                        <div class="card-body d-flex gap-3">
                            <a href="/users/profile/${data.review.user.id}">
                                <img src="${data.review.avatar_url || '/static/images/default-avatar.png'}" class="rounded-circle" width="48" height="48" alt="${data.review.user}">
                            </a>
                            <div class="flex-grow-1">
                                <div class="d-flex justify-content-between align-items-center">
                                    <a href="/users/profile/${data.review.user_id}" class="fw-bold text-decoration-none text-white">${data.review.user}</a>
                                    <span>Оценка: ${data.review.rating}/10</span>
                                </div>
                                <p class="mt-2 mb-1">${data.review.text}</p>
                                <small class="text-soft">${formattedDate}</small>
                            </div>
                        </div>
                    </div>`;

                    reviewsContainer.insertAdjacentHTML("afterbegin", reviewHTML);
                    reviewForm.reset();

                    // Показываем все сообщения из gamification
                    if (data.messages && Array.isArray(data.messages)) {
                        data.messages.forEach(msg => showToast(msg, "info"));
                    }
                } else {
                    showToast("Ошибка: рецензия не была опубликована.", "danger");
                }
            } catch (err) {
                showToast("Ошибка при публикации рецензии.", "danger");
            }
        });
    }
});