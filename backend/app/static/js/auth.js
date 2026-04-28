(function () {
    const TOKEN_KEY = "rag_token";

    function setToken(token) {
        localStorage.setItem(TOKEN_KEY, token);
    }

    function parseError(payload, fallback) {
        if (!payload) return fallback;
        if (typeof payload.detail === "string") return payload.detail;
        return fallback;
    }

    async function postJson(url, body) {
        const response = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
        });

        const payload = await response.json().catch(function () {
            return null;
        });

        if (!response.ok) {
            throw new Error(parseError(payload, "Request failed"));
        }

        return payload;
    }

    async function onLoginSubmit(event) {
        event.preventDefault();
        const form = event.currentTarget;
        const email = form.email.value.trim();
        const password = form.password.value;

        try {
            const data = await postJson("/api/auth/login", { email, password });
            setToken(data.access_token);
            showFlash("Login successful.", "success");
            window.location.href = "/chat";
        } catch (error) {
            showFlash(error.message || "Login failed.", "error");
        }
    }

    async function onRegisterSubmit(event) {
        event.preventDefault();
        const form = event.currentTarget;
        const body = {
            username: form.username.value.trim(),
            email: form.email.value.trim(),
            password: form.password.value,
        };

        try {
            const data = await postJson("/api/auth/register", body);
            setToken(data.access_token);
            showFlash("Registration successful.", "success");
            window.location.href = "/chat";
        } catch (error) {
            showFlash(error.message || "Registration failed.", "error");
        }
    }

    const loginForm = document.getElementById("login-form");
    if (loginForm) {
        loginForm.addEventListener("submit", onLoginSubmit);
    }

    const registerForm = document.getElementById("register-form");
    if (registerForm) {
        registerForm.addEventListener("submit", onRegisterSubmit);
    }
})();

