
document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById(
        "luxe-purchase-form"
    );

    const dialog = document.getElementById(
        "luxe-image-dialog"
    );

    const preview = document.getElementById(
        "luxe-preview-image"
    );

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    document.querySelectorAll(
        "[data-preview]"
    ).forEach(button => {

        button.addEventListener("click", () => {

            if (!dialog || !preview) return;

            const url = new URL(
                button.dataset.preview,
                window.location.href
            );

            if (url.origin !== window.location.origin) {
                return;
            }

            preview.src = url.href;

            dialog.showModal();

        });

    });

    document.querySelector(
        "[data-close-preview]"
    )?.addEventListener("click", () => {

        dialog?.close();

    });

    if (!form) return;

    const quantity = document.getElementById(
        "luxe-quantity"
    );

    const price = document.getElementById(
        "luxe-price"
    );

    const total = document.getElementById(
        "luxe-total"
    );

    const stock = document.getElementById(
        "luxe-stock"
    );

    const variants = Array.from(
        form.querySelectorAll(
            'input[name="variant"]'
        )
    );

    const formatter = new Intl.NumberFormat(
        "en-IN",
        {
            style: "currency",
            currency: "INR"
        }
    );

    let currentPrice = Number(
        total.dataset.basePrice
    );

    function normalizeQuantity() {

        const max = Math.max(
            1,
            Number(quantity.max) || 1
        );

        quantity.value = Math.min(
            max,
            Math.max(
                1,
                Math.floor(
                    Number(quantity.value) || 1
                )
            )
        );

    }

    function updateTotal() {

        normalizeQuantity();

        if (
            variants.length &&
            !form.querySelector(
                'input[name="variant"]:checked'
            )
        ) {

            total.textContent = "—";
            return;

        }

        total.textContent = formatter.format(
            currentPrice * Number(quantity.value)
        );

    }

    variants.forEach(variant => {

        variant.addEventListener("change", () => {

            if (!variant.checked) return;

            currentPrice = Number(
                variant.dataset.price
            );

            quantity.max = Number(
                variant.dataset.stock
            );

            price.textContent = formatter.format(
                currentPrice
            );

            stock.textContent =
                Number(variant.dataset.stock) > 0
                ? "In stock"
                : "Currently unavailable";

            updateTotal();

        });

    });

    document.querySelector(
        "[data-quantity-minus]"
    )?.addEventListener("click", () => {

        quantity.value =
            Number(quantity.value) - 1;

        updateTotal();

    });

    document.querySelector(
        "[data-quantity-plus]"
    )?.addEventListener("click", () => {

        quantity.value =
            Number(quantity.value) + 1;

        updateTotal();

    });

    quantity.addEventListener(
        "change",
        updateTotal
    );

    quantity.addEventListener(
        "input",
        updateTotal
    );

    document.querySelector(
        "[data-scroll-purchase]"
    )?.addEventListener("click", () => {

        form.scrollIntoView({

            behavior:
                reducedMotion ? "auto" : "smooth",

            block: "center"

        });

        const selected = form.querySelector(
            'input[name="variant"]:checked'
        );

        if (variants.length && !selected) {

            variants.find(
                item => !item.disabled
            )?.focus({
                preventScroll: true
            });

        } else {

            form.querySelector(
                ".luxe-add-button"
            )?.focus({
                preventScroll: true
            });

        }

    });

    updateTotal();

});

