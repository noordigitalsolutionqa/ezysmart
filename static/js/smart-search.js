document.addEventListener('DOMContentLoaded', () => {

    const input = document.querySelector('#smart-search-input');
    const panel = document.querySelector('#smart-search-results');

    if (!input || !panel) return;

    let timer;
    let controller;

    function clearResults() {
        panel.replaceChildren();
        panel.hidden = true;
    }

    input.addEventListener('input', () => {

        clearTimeout(timer);

        if (controller) controller.abort();

        const query = input.value.trim();

        if (query.length < 2) {
            clearResults();
            return;
        }

        timer = setTimeout(async () => {

            controller = new AbortController();

            try {

                const endpoint = input.dataset.endpoint;

                const response = await fetch(
                    endpoint + '?q=' + encodeURIComponent(query),
                    {signal: controller.signal}
                );

                if (!response.ok) {
                    clearResults();
                    return;
                }

                const data = await response.json();

                if (input.value.trim() !== query) return;

                panel.replaceChildren();

                for (const product of data.results) {

                    const link = document.createElement('a');

                    link.href = product.url;

                    const name = document.createElement('strong');

                    name.textContent = product.name;

                    const price = document.createElement('span');

                    price.textContent = '₹' + product.price;

                    link.append(name, price);

                    panel.appendChild(link);
                }

                panel.hidden = data.results.length === 0;

            } catch (error) {

                if (error.name !== 'AbortError') {
                    clearResults();
                }

            }

        }, 300);

    });

    document.addEventListener('click', event => {

        if (!event.target.closest('.smart-search')) {

            clearTimeout(timer);

            if (controller) controller.abort();

            clearResults();
        }

    });

    input.addEventListener('keydown', event => {

        if (event.key === 'Escape') {

            clearTimeout(timer);

            if (controller) controller.abort();

            clearResults();
        }

    });

});
