
document.addEventListener("DOMContentLoaded", () => {

    const track = document.getElementById(
        "ezy-campaign-track"
    );

    const controls = document.getElementById(
        "ezy-campaign-controls"
    );

    if (!track || !controls) return;

    const slides = Array.from(track.children);

    if (slides.length < 2) return;

    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    ).matches;

    const dots = [];

    function activate(index) {

        dots.forEach((dot, position) => {

            const active = position === index;

            dot.classList.toggle("active", active);

            dot.setAttribute(
                "aria-pressed",
                String(active)
            );

        });

    }

    slides.forEach((slide, index) => {

        const button = document.createElement(
            "button"
        );

        button.type = "button";

        button.className = "ezy-campaign-dot";

        button.setAttribute(
            "aria-label",
            `View collection ${index + 1}`
        );

        button.addEventListener("click", () => {

            track.scrollTo({

                left:
                    slide.offsetLeft
                    - slides[0].offsetLeft,

                behavior:
                    reducedMotion ? "auto" : "smooth"

            });

        });

        controls.appendChild(button);

        dots.push(button);

    });

    let pending = false;

    track.addEventListener("scroll", () => {

        if (pending) return;

        pending = true;

        requestAnimationFrame(() => {

            const position = track.scrollLeft;

            let nearest = 0;
            let distance = Infinity;

            slides.forEach((slide, index) => {

                const offset =
                    slide.offsetLeft
                    - slides[0].offsetLeft;

                const difference = Math.abs(
                    position - offset
                );

                if (difference < distance) {

                    nearest = index;
                    distance = difference;

                }

            });

            activate(nearest);

            pending = false;

        });

    }, {passive: true});

    activate(0);

});

