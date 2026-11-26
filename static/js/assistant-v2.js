
document.addEventListener("DOMContentLoaded", () => {

    const findFirst = selectors => {

        for (const selector of selectors) {

            const element =
                document.querySelector(selector);

            if (element) return element;

        }

        return null;

    };

    const launcher = findFirst([

        "#assistant-toggle",
        "#assistant-launcher",
        "#assistant-button",
        "#assistant-fab",
        ".assistant-toggle",
        ".assistant-launcher",
        ".assistant-fab",
        ".assistant-trigger",
        ".ezy-assistant-toggle",
        ".ezy-assistant-launcher",
        "[data-assistant-toggle]"

    ]);

    const panel = findFirst([

        "#assistant-panel",
        "#assistant-window",
        "#assistant-chat",
        ".assistant-panel",
        ".assistant-window",
        ".assistant-chat-panel",
        ".ezy-assistant-panel",
        "[data-assistant-panel]"

    ]);

    if (launcher) {

        launcher.classList.add(
            "ezy-assistant-launcher-v2"
        );

        if (!launcher.hasAttribute("aria-label")) {

            launcher.setAttribute(
                "aria-label",
                "Open shopping assistant"
            );

        }

    }

    if (!panel) {

        console.warn(
            "EZY Assistant V2: existing panel not identified."
        );

        return;

    }

    panel.classList.add(
        "ezy-assistant-panel-v2"
    );

    const header = panel.querySelector(

        ".assistant-header, " +
        ".ezy-assistant-header, " +
        "[data-assistant-header], header"

    );

    if (header) {

        header.classList.add(
            "ezy-assistant-header-v2"
        );

    }

    const messages = panel.querySelector(

        "#assistant-messages, " +
        ".assistant-messages, " +
        ".ezy-assistant-messages, " +
        "[data-assistant-messages]"

    );

    if (messages) {

        messages.classList.add(
            "ezy-assistant-messages-v2"
        );

    }

    const input = panel.querySelector(

        'input[name="message"], ' +
        '#assistant-input, ' +
        '.assistant-input, ' +
        'textarea[name="message"], ' +
        'input[type="text"]'

    );

    if (!input) return;

    if (
        panel.querySelector(
            ".ezy-assistant-shortcuts"
        )
    ) return;

    const shortcuts = [

        ["Under ₹500", "Show products under 500"],
        ["Under ₹1000", "Show products under 1000"],
        ["Kurtis", "Show kurtis"],
        ["Sarees", "Show sarees"],
        ["Handbags", "Show handbags"],
        ["Jewellery", "Show jewellery"],
        ["New Arrivals", "Show new arrivals"],
        ["My Orders", "Show my orders"]

    ];

    const container =
        document.createElement("section");

    container.className =
        "ezy-assistant-shortcuts";

    const title =
        document.createElement("strong");

    title.textContent =
        "QUICK SHOPPING SUGGESTIONS";

    container.appendChild(title);

    const grid =
        document.createElement("div");

    grid.className =
        "ezy-assistant-shortcut-grid";

    shortcuts.forEach(([label, query]) => {

        const button =
            document.createElement("button");

        button.type = "button";
        button.textContent = label;

        button.addEventListener("click", () => {

            input.value = query;

            input.dispatchEvent(
                new Event(
                    "input",
                    { bubbles: true }
                )
            );

            input.focus();

        });

        grid.appendChild(button);

    });

    container.appendChild(grid);

    const note =
        document.createElement("p");

    note.className =
        "ezy-assistant-language-note";

    note.textContent =
        "English • Malayalam • Manglish keywords";

    container.appendChild(note);

    if (header) {

        header.insertAdjacentElement(
            "afterend",
            container
        );

    } else if (messages) {

        messages.insertAdjacentElement(
            "beforebegin",
            container
        );

    } else {

        panel.prepend(container);

    }

});

