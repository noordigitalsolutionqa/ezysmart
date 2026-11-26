"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const sheet = document.getElementById(
        "ezy-filter-sheet"
    );

    if (sheet) {

        document.querySelectorAll(
            "[data-open-filters]"
        ).forEach(button => {

            button.addEventListener("click", () => {

                if (!sheet.open) {
                    sheet.showModal();
                }

            });

        });

        document.querySelectorAll(
            "[data-close-filters]"
        ).forEach(button => {

            button.addEventListener("click", () => {

                sheet.close();

            });

        });

        sheet.addEventListener("click", event => {

            if (event.target !== sheet) return;

            const bounds = sheet.getBoundingClientRect();

            const outside =
                event.clientX < bounds.left ||
                event.clientX > bounds.right ||
                event.clientY < bounds.top ||
                event.clientY > bounds.bottom;

            if (outside) sheet.close();

        });

    }

});
