(function () {
    const TOKEN_KEY = "rag_token";

    function token() {
        return localStorage.getItem(TOKEN_KEY);
    }

    function headers() {
        const auth = token();
        return {
            "Content-Type": "application/json",
            Authorization: auth ? "Bearer " + auth : "",
        };
    }

    function addMessage(role, text) {
        const wrap = document.getElementById("chat-messages");
        if (!wrap) return;

        const node = document.createElement("div");
        node.className = "chat-msg " + (role === "user" ? "user" : "assistant");
        node.textContent = text;
        wrap.appendChild(node);
        wrap.scrollTop = wrap.scrollHeight;
    }

    function getDocumentId() {
        const field = document.getElementById("chat-document-id");
        if (!field || !field.value) return null;
        const parsed = Number(field.value);
        return Number.isFinite(parsed) && parsed > 0 ? parsed : null;
    }

    async function sendMessage(event) {
        event.preventDefault();
        const input = document.getElementById("chat-input");
        if (!input) return;

        const message = (input.value || "").trim();
        if (!message) return;

        const body = {
            message: message,
            document_id: getDocumentId(),
        };

        addMessage("user", message);
        input.value = "";

        try {
            const response = await fetch("/api/chat/", {
                method: "POST",
                headers: headers(),
                body: JSON.stringify(body),
            });

            const payload = await response.json().catch(function () {
                return null;
            });

            if (!response.ok) {
                throw new Error((payload && payload.detail) || "Chat request failed.");
            }

            let assistantText = payload.answer || "No answer returned.";
            if (Array.isArray(payload.sources) && payload.sources.length > 0) {
                assistantText += "\n\nSources:\n- " + payload.sources.join("\n- ");
            }
            addMessage("assistant", assistantText);
        } catch (error) {
            showFlash(error.message || "Chat request failed.", "error");
        }
    }

    async function loadHistory() {
        const wrap = document.getElementById("chat-messages");
        if (!wrap) return;

        const documentId = getDocumentId();
        const query = documentId ? "?document_id=" + encodeURIComponent(documentId) : "";

        try {
            const response = await fetch("/api/chat/history" + query, {
                headers: headers(),
            });
            const payload = await response.json().catch(function () {
                return [];
            });

            if (!response.ok) {
                throw new Error((payload && payload.detail) || "Could not load chat history.");
            }

            wrap.innerHTML = "";
            if (!Array.isArray(payload) || payload.length === 0) {
                addMessage("assistant", "No chat history found.");
                return;
            }

            payload.forEach(function (item) {
                addMessage(item.role || "assistant", item.content || "");
            });
        } catch (error) {
            showFlash(error.message || "Could not load chat history.", "error");
        }
    }

    const chatForm = document.getElementById("chat-form");
    if (chatForm) {
        chatForm.addEventListener("submit", sendMessage);
    }

    const historyButton = document.getElementById("load-history");
    if (historyButton) {
        historyButton.addEventListener("click", loadHistory);
    }

    if (chatForm) {
        loadHistory();
    }
})();

