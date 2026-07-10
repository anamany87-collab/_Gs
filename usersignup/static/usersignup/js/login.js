document.addEventListener("DOMContentLoaded", function() {
    // ==================== PASSWORD TOGGLE ====================
    const togglePassword = document.getElementById("togglePassword");
    const passwordInput = document.getElementById("id_password");

    if (togglePassword && passwordInput) {
        const eyeOpen = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" fill="none" viewBox="0 0 24 24" stroke="#666" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
            <path stroke-linecap="round" stroke-linejoin="round" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
        </svg>`;

        const eyeClosed = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" fill="none" viewBox="0 0 24 24" stroke="#666" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21" />
        </svg>`;

        togglePassword.addEventListener("click", function() {
            if (passwordInput.type === "password") {
                passwordInput.type = "text";
                togglePassword.innerHTML = eyeClosed;
                togglePassword.setAttribute("aria-label", "Hide password");
            } else {
                passwordInput.type = "password";
                togglePassword.innerHTML = eyeOpen;
                togglePassword.setAttribute("aria-label", "Show password");
            }
        });
    }

    // ==================== FORM SUBMIT HANDLING ====================
    const form = document.querySelector("form");

    if (form) {
        form.addEventListener("submit", function(e) {
            const usernameInput = document.getElementById("id_username");
            const passwordInput = document.getElementById("id_password");

            // Client-side validation
            if (usernameInput && passwordInput) {
                if (!usernameInput.value.trim() || !passwordInput.value.trim()) {
                    e.preventDefault();

                    // Create nice error message
                    const errorMsg = document.createElement("div");
                    errorMsg.style.cssText = "color: #d32f2f; background: #ffebee; padding: 10px; border-radius: 6px; margin: 10px 0; font-size: 14px;";
                    errorMsg.textContent = "Please enter your username/email/phone and password.";

                    // Insert error before the submit button
                    const submitBtn = form.querySelector("button[type='submit']");
                    if (submitBtn) {
                        submitBtn.parentNode.insertBefore(errorMsg, submitBtn);
                    }

                    // Auto-remove error after 4 seconds
                    setTimeout(() => {
                        if (errorMsg.parentNode) errorMsg.parentNode.removeChild(errorMsg);
                    }, 4000);

                    return false;
                }
            }

            // Show loading state on button
            const submitButton = form.querySelector("button[type='submit']");
            if (submitButton) {
                submitButton.disabled = true;
                submitButton.style.opacity = "0.7";
                submitButton.style.cursor = "not-allowed";
                submitButton.innerHTML = "Logging in...";
            }
        });
    }
});
