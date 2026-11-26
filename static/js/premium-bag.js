
document.addEventListener("DOMContentLoaded", () => {

    document.querySelectorAll(
        ".luxe-bag-quantity-form"
    ).forEach(form => {

        const input = form.querySelector(
            'input[name="quantity"]'
        );

        if (!input) return;

        function changeQuantity(amount) {

            const minimum = Number(input.min) || 1;

            const maximum = Number(input.max) || 1;

            const current = Math.floor(
                Number(input.value) || 1
            );

            input.value = Math.min(
                maximum,
                Math.max(
                    minimum,
                    current + amount
                )
            );

        }

        form.querySelector(
            "[data-bag-minus]"
        )?.addEventListener("click", () => {

            changeQuantity(-1);

        });

        form.querySelector(
            "[data-bag-plus]"
        )?.addEventListener("click", () => {

            changeQuantity(1);

        });

    });

});

