"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const track = document.getElementById(
        "ezy-offer-track"
    );

    const dots = document.getElementById(
        "ezy-offer-dots"
    );

    if (!track || !dots) return;

    const slides = Array.from(track.children);

    if (slides.length < 2) return;

    const buttons = slides.map((slide, index) => {

        const button = document.createElement(
            "button"
        );

        button.type = "button";

        button.setAttribute(
            "aria-label",
            `View offer ${index + 1}`
        );

        button.addEventListener("click", () => {

            track.scrollTo({

                left: index * track.clientWidth,

                behavior: window.matchMedia(
                    "(prefers-reduced-motion: reduce)"
                ).matches ? "auto" : "smooth"

            });

        });

        dots.appendChild(button);

        return button;

    });

    function update() {

        const current = Math.round(
            track.scrollLeft / track.clientWidth
        );

        buttons.forEach((button, index) => {

            button.classList.toggle(
                "active",
                current === index
            );

            button.setAttribute(
                "aria-pressed",
                String(current === index)
            );

        });

    }

    track.addEventListener(
        "scroll",
        update,
        {passive: true}
    );

    update();

});
