
document.addEventListener("DOMContentLoaded", () => {

    const checkout = document.querySelector(
        ".luxe-checkout"
    );

    if (!checkout) return;

    const forms = checkout.querySelectorAll(
        "form"
    );

    forms.forEach(form => {

        if (form.method.toLowerCase() !== "post") {
            return;
        }

        const token = form.querySelector(
            '[name="checkout_token"], [name="token"]'
        );

        if (!token) return;

        const action = new URL(
            form.action,
            window.location.href
        );

        if (
            action.origin !== window.location.origin
            || action.pathname !== window.location.pathname
        ) {
            return;
        }

        let submitting = false;

        form.addEventListener("submit", event => {

            if (submitting) {

                event.preventDefault();
                return;

            }

            if (event.defaultPrevented) return;

            submitting = true;

            form.setAttribute(
                "aria-busy",
                "true"
            );

            const button = event.submitter;

            if (
                button &&
                button.tagName === "BUTTON"
            ) {

                button.dataset.originalText =
                    button.textContent;

                button.textContent =
                    "Processing order…";

            }

        });

        window.addEventListener("pageshow", () => {

            submitting = false;

            form.removeAttribute("aria-busy");

            form.querySelectorAll(
                "[data-original-text]"
            ).forEach(button => {

                button.textContent =
                    button.dataset.originalText;

                delete button.dataset.originalText;

            });

        });

    });

});

