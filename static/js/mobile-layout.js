
(() => {

    function visible(element) {

        if (!element) return false;

        const style = getComputedStyle(element);
        const rect = element.getBoundingClientRect();

        return (
            style.display !== "none" &&
            style.visibility !== "hidden" &&
            rect.width > 0 &&
            rect.height > 0
        );

    }

    function fixed(element) {

        return visible(element) &&
            getComputedStyle(element).position === "fixed";

    }

    function adjustLayout() {

        const root = document.documentElement;

        if (window.innerWidth > 767) {

            [
                "--ezy-purchase-offset",
                "--ezy-assistant-offset",
                "--ezy-chat-offset"
            ].forEach(property => {

                root.style.removeProperty(property);

            });

            return;

        }

        const height = window.innerHeight;

        const nav = document.querySelector(
            ".ezy-bottom-nav"
        );

        const navHeight = fixed(nav)
            ? Math.max(
                0,
                height - nav.getBoundingClientRect().top
            )
            : 0;

        root.style.setProperty(
            "--ezy-purchase-offset",
            `${navHeight}px`
        );

        let occupied = navHeight;

        document.querySelectorAll(

            ".luxe-bag-sticky, " +
            ".ezy-sticky-purchase, " +
            ".luxe-detail-sticky, " +
            ".sticky-purchase"

        ).forEach(element => {

            if (!fixed(element)) return;

            const rect =
                element.getBoundingClientRect();

            if (rect.bottom >= height - 250) {

                occupied = Math.max(
                    occupied,
                    height - rect.top
                );

            }

        });

        const launcherOffset = occupied + 14;

        root.style.setProperty(
            "--ezy-assistant-offset",
            `${launcherOffset}px`
        );

        root.style.setProperty(
            "--ezy-chat-offset",
            `${launcherOffset + 58}px`
        );

    }

    let frame = 0;

    function schedule() {

        cancelAnimationFrame(frame);

        frame = requestAnimationFrame(
            adjustLayout
        );

    }

    document.addEventListener(
        "DOMContentLoaded",
        () => {

            schedule();

            if ("ResizeObserver" in window) {

                const observer =
                    new ResizeObserver(schedule);

                document.querySelectorAll(

                    ".ezy-bottom-nav, " +
                    ".luxe-bag-sticky, " +
                    ".ezy-sticky-purchase, " +
                    ".luxe-detail-sticky"

                ).forEach(element => {

                    observer.observe(element);

                });

            }

        }
    );

    window.addEventListener(
        "resize",
        schedule
    );

    window.addEventListener(
        "pageshow",
        schedule
    );

    window.addEventListener(
        "load",
        schedule
    );

})();

