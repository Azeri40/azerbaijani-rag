(function () {
    const TOKEN_KEY = "rag_token";

    function getToken() {
        return localStorage.getItem(TOKEN_KEY);
    }

    function authHeaders(base) {
        const headers = base ? Object.assign({}, base) : {};
        const token = getToken();
        if (token) {
            headers.Authorization = "Bearer " + token;
        }
        return headers;
    }

    function prettyBytes(size) {
        if (size < 1024) return size + " B";
        if (size < 1024 * 1024) return (size / 1024).toFixed(1) + " KB";
        return (size / (1024 * 1024)).toFixed(1) + " MB";
    }

    async function uploadFile(event) {
        event.preventDefault();
        const form = event.currentTarget;
        const fileInput = document.getElementById("upload-file");
        const resultBox = document.getElementById("upload-result");
        if (!fileInput || !fileInput.files || fileInput.files.length === 0) {
            showFlash("Please choose a file.", "warning");
            return;
        }

        const payload = new FormData();
        payload.append("file", fileInput.files[0]);

        try {
            const response = await fetch("/api/documents/upload", {
                method: "POST",
                headers: authHeaders(),
                body: payload,
            });

            const data = await response.json().catch(function () {
                return null;
            });

            if (!response.ok) {
                throw new Error((data && data.detail) || "Upload failed.");
            }

            if (resultBox) {
                resultBox.textContent = JSON.stringify(data, null, 2);
            }
            showFlash("Upload request accepted. Indexing runs in background.", "success");
            form.reset();
        } catch (error) {
            showFlash(error.message || "Upload failed.", "error");
        }
    }

    async function loadDocuments() {
        const body = document.getElementById("documents-body");
        if (!body) return;

        try {
            const response = await fetch("/api/documents/", {
                headers: authHeaders({ "Content-Type": "application/json" }),
            });
            const docs = await response.json().catch(function () {
                return [];
            });

            if (!response.ok) {
                throw new Error((docs && docs.detail) || "Could not load documents.");
            }

            if (!Array.isArray(docs) || docs.length === 0) {
                body.innerHTML = "<tr><td colspan=\"7\" class=\"muted\">No documents found.</td></tr>";
                return;
            }

            body.innerHTML = docs
                .map(function (doc) {
                    return "<tr>"
                        + "<td>" + doc.id + "</td>"
                        + "<td>" + (doc.filename || "") + "</td>"
                        + "<td>" + (doc.file_type || "") + "</td>"
                        + "<td>" + prettyBytes(doc.file_size || 0) + "</td>"
                        + "<td>" + (doc.is_indexed ? "Yes" : "No") + "</td>"
                        + "<td>" + new Date(doc.created_at).toLocaleString() + "</td>"
                        + "<td><button class=\"btn secondary delete-doc\" data-id=\"" + doc.id + "\">Delete</button></td>"
                        + "</tr>";
                })
                .join("");

            body.querySelectorAll(".delete-doc").forEach(function (button) {
                button.addEventListener("click", function () {
                    deleteDocument(button.getAttribute("data-id"));
                });
            });
        } catch (error) {
            showFlash(error.message || "Could not load documents.", "error");
        }
    }

    async function deleteDocument(documentId) {
        if (!documentId) return;

        try {
            const response = await fetch("/api/documents/" + documentId, {
                method: "DELETE",
                headers: authHeaders(),
            });
            if (!response.ok) {
                const payload = await response.json().catch(function () {
                    return null;
                });
                throw new Error((payload && payload.detail) || "Delete failed.");
            }

            showFlash("Document deleted.", "success");
            loadDocuments();
        } catch (error) {
            showFlash(error.message || "Delete failed.", "error");
        }
    }

    const uploadForm = document.getElementById("upload-form");
    if (uploadForm) {
        uploadForm.addEventListener("submit", uploadFile);
    }

    const refreshButton = document.getElementById("refresh-documents");
    if (refreshButton) {
        refreshButton.addEventListener("click", loadDocuments);
        loadDocuments();
    }
})();

