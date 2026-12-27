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
        sendButton.textContent = "\u2026";

        textarea.readOnly = true;

        const loading = document.createElement("div");
        loading.className = "loading-indicator";
        loading.textContent = "Generating response...";

        composer.before(loading);
    });
});


/* Chat options and delete confirmation */

document.addEventListener("DOMContentLoaded", function () {

    const menuButtons = document.querySelectorAll(".chat-menu-btn");
    const deleteForms = document.querySelectorAll(".delete-chat-form");

    function closeAllMenus() {
        menuButtons.forEach(function (button) {
            const menuId = button.getAttribute("aria-controls");
            const menu = document.getElementById(menuId);

            if (menu) {
                menu.hidden = true;
            }

            button.setAttribute("aria-expanded", "false");
        });
    }

    menuButtons.forEach(function (button) {

        button.addEventListener("click", function (event) {
            event.stopPropagation();

            const menuId = button.getAttribute("aria-controls");
            const menu = document.getElementById(menuId);

            if (!menu) {
                return;
            }

            const wasOpen = !menu.hidden;

            closeAllMenus();

            if (!wasOpen) {
                menu.hidden = false;
                button.setAttribute("aria-expanded", "true");
            }
        });

    });

    document.addEventListener("click", function (event) {
        if (!event.target.closest(".chat-options-menu")) {
            closeAllMenus();
        }
    });

    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {
            const openButton = document.querySelector(
                '.chat-menu-btn[aria-expanded="true"]'
            );

            if (openButton) {
                event.preventDefault();
                closeAllMenus();
                openButton.focus();
            }
        }

    });

    deleteForms.forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const confirmed = window.confirm(
                "Are you sure you want to delete this chat?\n\n" +
                "This conversation and all its messages will be " +
                "permanently deleted. This action cannot be undone."
            );

            if (!confirmed) {
                event.preventDefault();
                closeAllMenus();

                const row = form.closest(".chat-history-row");
                const button = row.querySelector(".chat-menu-btn");

                if (button) {
                    button.focus();
                }
            }

        });

    });

});


/* Mobile sidebar functionality */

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

        sidebar.querySelectorAll(".chat-options-menu").forEach(
            function (menu) {
                menu.hidden = true;
            }
        );

        sidebar.querySelectorAll(".chat-menu-btn").forEach(
            function (button) {
                button.setAttribute("aria-expanded", "false");
            }
        );

        if (window.innerWidth <= 768) {
            menuToggle.focus();
        }
    }

    menuToggle.addEventListener("click", openSidebar);

    sidebarClose.addEventListener("click", closeSidebar);

    overlay.addEventListener("click", closeSidebar);

    document.addEventListener("keydown", function (event) {
        if (
            event.key === "Escape" &&
            !event.defaultPrevented &&
            sidebar.classList.contains("open")
        ) {
            closeSidebar();
        }
    });

    window.addEventListener("resize", function () {
        if (window.innerWidth > 768) {
            closeSidebar();
        }
    });

});
