"use strict";

function repairProductImage(image) {

    if (image.dataset.fallbackApplied) return;

    const fallback = document.querySelector(
        'meta[name="ezy-image-fallback"]'
    );

    if (!fallback) return;

    image.dataset.fallbackApplied = "true";

    image.removeAttribute("srcset");

    image.src = fallback.content;

    image.classList.add(
        "ezy-fallback-image"
    );

}

function isProductImage(image) {

    return image instanceof HTMLImageElement &&
        image.closest(
            ".ezy-product-photo, " +
            ".ezy-gallery-main, " +
            ".ezy-category-icon, " +
            ".ezy-offer-photo, " +
            ".ezy-detail-media"
        );

}

document.addEventListener("error", event => {

    if (isProductImage(event.target)) {

        repairProductImage(event.target);

    }

}, true);

document.addEventListener("DOMContentLoaded", () => {

    document.querySelectorAll("img").forEach(image => {

        if (
            isProductImage(image) &&
            image.complete &&
            image.naturalWidth === 0
        ) {

            repairProductImage(image);

        }

    });

});
