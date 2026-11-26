
document.addEventListener('DOMContentLoaded', () => {

    const toggle = document.querySelector('#ezy-chat-toggle');
    const windowBox = document.querySelector('#ezy-chat-window');
    const close = document.querySelector('#ezy-chat-close');
    const messages = document.querySelector('#ezy-chat-messages');
    const form = document.querySelector('#ezy-chat-form');
    const input = document.querySelector('#ezy-chat-input');

    if (!toggle || !windowBox || !form) return;

    let busy = false;

    function scrollBottom(){

        messages.scrollTop = messages.scrollHeight;

    }

    function addMessage(text, type){

        const element = document.createElement('div');

        element.className = 'ezy-message ' + type;

        element.textContent = text;

        messages.appendChild(element);

        scrollBottom();

        return element;

    }

    function safeURL(value){

        try{

            const url = new URL(value, location.origin);

            if(url.origin !== location.origin) return null;

            if(!['http:', 'https:'].includes(url.protocol)){
                return null;
            }

            return url.href;

        }catch(error){

            return null;

        }

    }

    function addProduct(product){

        const url = safeURL(product.url);

        if(!url) return;

        const card = document.createElement('a');

        card.className = 'ezy-chat-product';

        card.href = url;

        const imageURL = product.image
            ? safeURL(product.image)
            : null;

        if(imageURL){

            const image = document.createElement('img');

            image.src = imageURL;

            image.alt = product.name;

            image.loading = 'lazy';

            card.appendChild(image);

        }

        const details = document.createElement('div');

        const name = document.createElement('strong');

        name.textContent = product.name;

        const price = document.createElement('small');

        price.textContent = '₹' + product.price;

        details.append(name, price);

        card.appendChild(details);

        messages.appendChild(card);

    }

    function addLink(item){

        const url = safeURL(item.url);

        if(!url) return;

        const link = document.createElement('a');

        link.className = 'ezy-chat-link';

        link.href = url;

        link.textContent = item.label;

        messages.appendChild(link);

    }

    async function sendMessage(text){

        text = text.trim();

        if(!text || busy) return;

        busy = true;

        input.value = '';

        addMessage(text, 'user');

        const loading = addMessage(
            'Finding the best answer...',
            'bot'
        );

        try{

            const csrf = form.querySelector(
                '[name=csrfmiddlewaretoken]'
            ).value;

            const result = await fetch(
                form.dataset.endpoint,
                {
                    method:'POST',
                    credentials:'same-origin',
                    headers:{
                        'Content-Type':'application/json',
                        'X-CSRFToken':csrf
                    },
                    body:JSON.stringify({
                        message:text
                    })
                }
            );

            const data = await result.json();

            loading.remove();

            addMessage(
                data.message || 'Please try again.',
                'bot'
            );

            for(const product of data.products || []){

                addProduct(product);

            }

            for(const item of data.links || []){

                addLink(item);

            }

        }catch(error){

            loading.remove();

            addMessage(
                'Unable to connect. Please try again.',
                'bot'
            );

        }finally{

            busy = false;

            scrollBottom();

        }

    }

    toggle.addEventListener('click', () => {

        windowBox.hidden = !windowBox.hidden;

        toggle.setAttribute(
            'aria-expanded',
            String(!windowBox.hidden)
        );

        if(!windowBox.hidden) input.focus();

    });

    close.addEventListener('click', () => {

        windowBox.hidden = true;

        toggle.setAttribute('aria-expanded','false');

        toggle.focus();

    });

    form.addEventListener('submit', event => {

        event.preventDefault();

        sendMessage(input.value);

    });

    document.querySelectorAll(
        '.ezy-quick-actions button'
    ).forEach(button => {

        button.addEventListener('click', () => {

            sendMessage(button.dataset.message);

        });

    });

    document.addEventListener('keydown', event => {

        if(event.key === 'Escape' && !windowBox.hidden){

            close.click();

        }

    });

});

