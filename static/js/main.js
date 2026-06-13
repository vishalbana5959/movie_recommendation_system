// Keep JavaScript lightweight: it improves UX but the Flask forms still work without it.
document.addEventListener("DOMContentLoaded", () => {
    const navToggle = document.querySelector("[data-nav-toggle]");
    const navMenu = document.querySelector("[data-nav-menu]");
    if (navToggle && navMenu) {
        navToggle.addEventListener("click", () => navMenu.classList.toggle("open"));
    }

    const passwordToggle = document.querySelector("[data-password-toggle]");
    const passwordInput = document.querySelector("[data-password-input]");
    if (passwordToggle && passwordInput) {
        passwordToggle.addEventListener("click", () => {
            const isPassword = passwordInput.type === "password";
            passwordInput.type = isPassword ? "text" : "password";
            passwordToggle.textContent = isPassword ? "Hide" : "Show";
        });
    }

    const suggestionInput = document.querySelector("[data-suggestion-input]");
    const suggestionBox = document.querySelector("[data-suggestion-box]");
    let activeTimer = null;

    if (suggestionInput && suggestionBox) {
        suggestionInput.addEventListener("input", () => {
            clearTimeout(activeTimer);
            const query = suggestionInput.value.trim();

            if (query.length < 2) {
                suggestionBox.style.display = "none";
                suggestionBox.innerHTML = "";
                return;
            }

            activeTimer = setTimeout(async () => {
                try {
                    const response = await fetch(`/api/suggestions?q=${encodeURIComponent(query)}`);
                    const suggestions = await response.json();
                    suggestionBox.innerHTML = "";

                    if (!suggestions.length) {
                        suggestionBox.style.display = "none";
                        return;
                    }

                    suggestions.forEach((title) => {
                        const button = document.createElement("button");
                        button.type = "button";
                        button.textContent = title;
                        button.addEventListener("click", () => {
                            suggestionInput.value = title;
                            suggestionBox.style.display = "none";
                        });
                        suggestionBox.appendChild(button);
                    });
                    suggestionBox.style.display = "block";
                } catch (error) {
                    suggestionBox.style.display = "none";
                }
            }, 220);
        });

        document.addEventListener("click", (event) => {
            if (!suggestionBox.contains(event.target) && event.target !== suggestionInput) {
                suggestionBox.style.display = "none";
            }
        });
    }
});
