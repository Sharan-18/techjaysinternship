window.addEventListener("load", function () {
    const conversationArea = document.querySelector(".conversation-area");

    const codeBlocks = document.querySelectorAll(
        ".assistant .message-content pre"
    );

    codeBlocks.forEach(function (block) {
        const code = block.querySelector("code");

        if (!code) {
            return;
        }

        const copyButton = document.createElement("button");

        copyButton.textContent = "Copy code";
        copyButton.className = "copy-code-btn";
        copyButton.type = "button";

        copyButton.addEventListener("click", async function () {
            try {
                await navigator.clipboard.writeText(code.textContent);

                copyButton.textContent = "Copied!";

                setTimeout(function () {
                    copyButton.textContent = "Copy code";
                }, 2000);

            } catch (error) {
                copyButton.textContent = "Copy failed";
            }
        });

        block.appendChild(copyButton);
    });

    if (conversationArea) {
        conversationArea.scrollTop = conversationArea.scrollHeight;
    }
});

document.addEventListener("DOMContentLoaded", function () {
    const composer = document.querySelector(".chat-composer");
    const textarea = document.querySelector(".chat-composer textarea");

    if (!composer || !textarea) {
        return;
    }

    textarea.addEventListener("keydown", function (event) {
        if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
            event.preventDefault();

            if (textarea.value.trim()) {
                composer.requestSubmit();
            }
        }
    });
});

document.addEventListener("DOMContentLoaded", function () {
    const composer = document.querySelector(".chat-composer");
    const textarea = document.querySelector(".chat-composer textarea");
    const sendButton = document.querySelector(".send-btn");

    if (!composer || !textarea || !sendButton) {
        return;
    }

    let isSubmitting = false;

    composer.addEventListener("submit", function (event) {
        if (isSubmitting || !textarea.value.trim()) {
            event.preventDefault();
            return;
        }

        isSubmitting = true;

        sendButton.disabled = true;
        sendButton.textContent = "…";

        textarea.readOnly = true;

        const loading = document.createElement("div");
        loading.className = "loading-indicator";
        loading.textContent = "Generating response...";

        composer.before(loading);
    });
});

document.addEventListener("DOMContentLoaded", function () {

    const sidebar = document.querySelector("#chat-sidebar");
    const menuToggle = document.querySelector(".menu-toggle");
    const sidebarClose = document.querySelector(".sidebar-close");

    if (!sidebar || !menuToggle || !sidebarClose) {
        return;
    }

    const overlay = document.createElement("div");
    overlay.className = "sidebar-overlay";
    document.body.appendChild(overlay);

    function openSidebar() {
        sidebar.classList.add("open");
        overlay.classList.add("active");
        menuToggle.setAttribute("aria-expanded", "true");
        sidebarClose.focus();
    }

    function closeSidebar() {
        sidebar.classList.remove("open");
        overlay.classList.remove("active");
        menuToggle.setAttribute("aria-expanded", "false");

        if (window.innerWidth <= 768) {
            menuToggle.focus();
        }
    }

    menuToggle.addEventListener("click", openSidebar);

    sidebarClose.addEventListener("click", closeSidebar);

    overlay.addEventListener("click", closeSidebar);

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && sidebar.classList.contains("open")) {
            closeSidebar();
        }
    });

    window.addEventListener("resize", function () {
        if (window.innerWidth > 768) {
            closeSidebar();
        }
    });

});
