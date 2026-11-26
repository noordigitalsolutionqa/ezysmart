
(() => {

    const parameters = new URLSearchParams(
        window.location.search
    );

    if (parameters.get("ui_audit") !== "1") {
        return;
    }

    function visible(element) {

        const rect = element.getBoundingClientRect();

        const style = getComputedStyle(element);

        return (
            rect.width > 0 &&
            rect.height > 0 &&
            style.display !== "none" &&
            style.visibility !== "hidden"
        );

    }

    function identify(element) {

        const id = element.id
            ? "#" + element.id
            : "";

        const classes =
            typeof element.className === "string"
                ? element.className
                    .trim()
                    .split(/\s+/)
                    .filter(Boolean)
                    .slice(0,3)
                    .join(".")
                : "";

        return (

            element.tagName.toLowerCase() +

            id +

            (classes ? "." + classes : "")

        );

    }

    function intersects(a,b) {

        return (

            a.left < b.right &&
            a.right > b.left &&
            a.top < b.bottom &&
            a.bottom > b.top

        );

    }

    function insideScroller(element) {

        let parent = element.parentElement;

        while (
            parent &&
            parent !== document.body
        ) {

            const style =
                getComputedStyle(parent);

            if (
                ["auto","scroll","hidden","clip"]
                .includes(style.overflowX)
            ) {

                return true;

            }

            parent = parent.parentElement;

        }

        return false;

    }

    function audit() {

        const width =
            document.documentElement.clientWidth;

        const height = window.innerHeight;

        const overflow = [];
        const brokenImages = [];
        const pendingImages = [];
        const smallTargets = [];
        const unlabeledInputs = [];
        const fixedElements = [];
        const overlaps = [];

        document.querySelectorAll("body *")
        .forEach(element => {

            if (
                element.closest("#ezy-ui-audit")
                || !visible(element)
            ) return;

            const rect =
                element.getBoundingClientRect();

            if (

                (
                    rect.right > width + 2
                    || rect.left < -2
                )

                && !insideScroller(element)

            ) {

                overflow.push({

                    element: identify(element),

                    width: Math.round(rect.width),

                    left: Math.round(rect.left),

                    right: Math.round(rect.right)

                });

            }

            if (
                getComputedStyle(element).position
                === "fixed"
            ) {

                fixedElements.push({

                    element: identify(element),

                    rect: {

                        left: rect.left,
                        right: rect.right,
                        top: rect.top,
                        bottom: rect.bottom

                    }

                });

            }

        });

        document.querySelectorAll("img")
        .forEach(image => {

            if (!visible(image)) return;

            if (
                image.complete &&
                image.naturalWidth === 0
            ) {

                brokenImages.push(
                    identify(image)
                );

            } else if (!image.complete) {

                pendingImages.push(
                    identify(image)
                );

            }

        });

        document.querySelectorAll(

            "button, a[href], input, select, textarea"

        ).forEach(element => {

            if (

                !visible(element) ||

                element.closest("#ezy-ui-audit") ||

                element.disabled

            ) return;

            const rect =
                element.getBoundingClientRect();

            if (
                rect.width < 24 ||
                rect.height < 24
            ) {

                smallTargets.push({

                    element: identify(element),

                    width: Math.round(rect.width),

                    height: Math.round(rect.height)

                });

            }

        });

        document.querySelectorAll(

            'input:not([type="hidden"]):not([type="submit"]):not([type="button"]):not([type="reset"]), select, textarea'

        ).forEach(element => {

            if (!visible(element)) return;

            const labelled = (

                element.labels?.length ||

                element.getAttribute("aria-label") ||

                element.getAttribute("aria-labelledby")

            );

            if (!labelled) {

                unlabeledInputs.push(
                    identify(element)
                );

            }

        });

        for (
            let i = 0;
            i < fixedElements.length;
            i++
        ) {

            for (
                let j = i + 1;
                j < fixedElements.length;
                j++
            ) {

                const first = fixedElements[i];
                const second = fixedElements[j];

                if (
                    intersects(
                        first.rect,
                        second.rect
                    )
                ) {

                    overlaps.push({

                        first: first.element,

                        second: second.element

                    });

                }

            }

        }

        const navigation =
            performance.getEntriesByType(
                "navigation"
            )[0];

        return {

            page: window.location.pathname,

            timestamp: new Date().toISOString(),

            viewport: {

                width,
                height,

                device_pixel_ratio:
                    window.devicePixelRatio

            },

            viewport_meta: Boolean(

                document.querySelector(
                    'meta[name="viewport"]'
                )

            ),

            horizontal_overflow_pixels: Math.max(

                0,

                document.documentElement.scrollWidth
                - width

            ),

            broken_images: brokenImages,

            pending_images: pendingImages,

            overflow_elements: overflow,

            small_touch_targets: smallTargets,

            unlabeled_inputs: unlabeledInputs,

            fixed_elements: fixedElements,

            possible_fixed_overlaps: overlaps,

            navigation_ms: navigation

                ? Math.round(
                    navigation.duration
                )

                : null

        };

    }

    function showPanel() {

        if (
            document.getElementById(
                "ezy-ui-audit"
            )
        ) return;

        const panel =
            document.createElement("section");

        panel.id = "ezy-ui-audit";

        panel.setAttribute(
            "aria-label",
            "Mobile diagnostic report"
        );

        const title =
            document.createElement("h2");

        title.textContent =
            "EZY Mobile UI Audit";

        const output =
            document.createElement("pre");

        const controls =
            document.createElement("div");

        let report = null;

        function refresh() {

            report = audit();

            output.textContent = [

                "Viewport: " +
                    report.viewport.width +
                    " × " +
                    report.viewport.height,

                "Horizontal overflow: " +
                    report.horizontal_overflow_pixels +
                    "px",

                "Broken images: " +
                    report.broken_images.length,

                "Pending images: " +
                    report.pending_images.length,

                "Overflow elements: " +
                    report.overflow_elements.length,

                "Small touch targets: " +
                    report.small_touch_targets.length,

                "Unlabelled inputs: " +
                    report.unlabeled_inputs.length,

                "Possible fixed overlaps: " +
                    report.possible_fixed_overlaps.length,

                "Viewport meta: " +
                    report.viewport_meta,

                "Navigation time: " +
                    report.navigation_ms +
                    "ms"

            ].join("\n");

        }

        function button(label, action) {

            const element =
                document.createElement("button");

            element.type = "button";

            element.textContent = label;

            element.addEventListener(
                "click",
                action
            );

            controls.appendChild(element);

        }

        button("Scan Again", refresh);

        button("Export JSON", () => {

            if (!report) return;

            const blob = new Blob(

                [JSON.stringify(report,null,2)],

                {type:"application/json"}

            );

            const url =
                URL.createObjectURL(blob);

            const link =
                document.createElement("a");

            link.href = url;

            link.download =
                "ezy-mobile-audit-" +
                Date.now() +
                ".json";

            link.click();

            setTimeout(
                () => URL.revokeObjectURL(url),
                1000
            );

        });

        button("Close", () => {

            panel.remove();

        });

        panel.append(
            title,
            output,
            controls
        );

        document.body.appendChild(panel);

        refresh();

    }

    if (
        document.readyState === "complete"
    ) {

        showPanel();

    } else {

        window.addEventListener(
            "load",
            showPanel,
            {once:true}
        );

    }

})();

