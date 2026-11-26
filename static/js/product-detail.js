"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const viewer = document.getElementById(
        "ezy-image-viewer"
    );

    const preview = document.getElementById(
        "ezy-preview-image"
    );

    if (viewer && preview) {

        document.querySelectorAll(
            "[data-image-preview]"
        ).forEach(button => {

            button.addEventListener("click", () => {

                const url = new URL(
                    button.dataset.imagePreview,
                    window.location.href
                );

                if (url.origin !== window.location.origin) {
                    return;
                }

                preview.src = url.href;

                viewer.showModal();

            });

        });

        viewer.querySelector(
            "[data-close-image]"
        )?.addEventListener("click", () => {

            viewer.close();

        });

        viewer.addEventListener("close", () => {

            preview.removeAttribute("src");

        });

    }

    const purchaseButton = document.querySelector(
        "[data-scroll-purchase]"
    );

    const purchaseForm = Array.from(
        document.querySelectorAll("form")
    ).find(form => {

        const action = new URL(
            form.action,
            window.location.href
        );

        return action.origin === window.location.origin &&
            action.pathname.startsWith("/cart/add/");

    });

    if (purchaseButton && purchaseForm) {

        purchaseButton.hidden = false;

        purchaseButton.addEventListener("click", () => {

            purchaseForm.scrollIntoView({
                behavior: window.matchMedia(
                    "(prefers-reduced-motion: reduce)"
                ).matches ? "auto" : "smooth",
                block: "center"
            });

            purchaseForm.classList.add(
                "ezy-purchase-highlight"
            );

            const control = purchaseForm.querySelector(
                "select, input[type='number'], button[type='submit']"
            );

            control?.focus({
                preventScroll: true
            });

            setTimeout(() => {

                purchaseForm.classList.remove(
                    "ezy-purchase-highlight"
                );

            }, 2000);

        });

    }

});

document.addEventListener("DOMContentLoaded", () => {

    const form = document.getElementById(
        "ezy-purchase-form"
    );

    if (!form) return;

    const quantity = document.getElementById(
        "ezy-quantity"
    );

    const total = document.getElementById(
        "ezy-purchase-total"
    );

    const variantInfo = document.getElementById(
        "ezy-selected-variant"
    );

    const variants = form.querySelectorAll(
        'input[name="variant"]'
    );

    const formatter = new Intl.NumberFormat(
        "en-IN",
        {
            style: "currency",
            currency: "INR"
        }
    );

    let unitPrice = Number(
        total.dataset.unitPrice
    );

    function updateTotal() {

        if (
            variants.length &&
            !form.querySelector(
                'input[name="variant"]:checked'
            )
        ) {
            total.textContent = "Select an option";
            return;
        }

        const maximum = Number(quantity.max) || 1;

        let count = Math.floor(
            Number(quantity.value) || 1
        );

        count = Math.max(
            1,
            Math.min(maximum, count)
        );

        quantity.value = count;

        total.textContent = formatter.format(
            unitPrice * count
        );

    }

    variants.forEach(variant => {

        variant.addEventListener("change", () => {

            unitPrice = Number(
                variant.dataset.price
            );

            quantity.max = variant.dataset.stock;

            if (variantInfo) {

                variantInfo.textContent =
                    formatter.format(unitPrice) +
                    " per item · In stock";

            }

            updateTotal();

        });

    });

    form.querySelector(
        "[data-quantity-minus]"
    )?.addEventListener("click", () => {

        quantity.value =
            Number(quantity.value) - 1;

        updateTotal();

    });

    form.querySelector(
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

    updateTotal();

});


document.addEventListener("DOMContentLoaded", () => {

    const gallery = document.querySelector(
        ".ezy-gallery-main"
    );

    if (!gallery) return;

    const slides = Array.from(
        gallery.querySelectorAll(
            ".ezy-gallery-slide"
        )
    );

    if (slides.length < 2) return;

    const indicators = document.createElement(
        "div"
    );

    indicators.className =
        "ezy-gallery-indicators";

    const buttons = slides.map((slide, index) => {

        const button = document.createElement(
            "button"
        );

        button.type = "button";

        button.setAttribute(
            "aria-label",
            `View photograph ${index + 1}`
        );

        button.addEventListener("click", () => {

            gallery.scrollTo({

                left: slide.offsetLeft -
                    slides[0].offsetLeft,

                behavior: window.matchMedia(
                    "(prefers-reduced-motion: reduce)"
                ).matches ? "auto" : "smooth"

            });

        });

        indicators.appendChild(button);

        return button;

    });

    function updateIndicators() {

        const index = Math.min(

            slides.length - 1,

            Math.max(
                0,
                Math.round(
                    gallery.scrollLeft /
                    gallery.clientWidth
                )
            )

        );

        buttons.forEach((button, position) => {

            button.classList.toggle(
                "active",
                position === index
            );

            button.setAttribute(
                "aria-pressed",
                String(position === index)
            );

        });

    }

    gallery.after(indicators);

    gallery.addEventListener(
        "scroll",
        updateIndicators,
        {passive: true}
    );

    updateIndicators();

});

