
document.addEventListener('DOMContentLoaded', () => {

    const banner = document.querySelector(
        '#ezy-install-banner'
    );

    const install = document.querySelector(
        '#ezy-install-button'
    );

    const dismiss = document.querySelector(
        '#ezy-install-dismiss'
    );

    const network = document.querySelector(
        '#ezy-network-status'
    );

    const updateBanner = document.querySelector(
        '#ezy-update-banner'
    );

    const updateButton = document.querySelector(
        '#ezy-update-button'
    );

    const iosDialog = document.querySelector(
        '#ezy-ios-install'
    );

    let installPrompt = null;

    const standalone =

        window.matchMedia(
            '(display-mode: standalone)'
        ).matches

        || navigator.standalone === true;

    const isIOS = /iphone|ipad|ipod/i.test(
        navigator.userAgent
    );

    function dismissed(){

        try{

            return sessionStorage.getItem(
                'ezy-install-dismissed'
            ) === 'yes';

        }catch(error){

            return false;

        }

    }

    window.addEventListener(
        'beforeinstallprompt',
        event => {

            event.preventDefault();

            installPrompt = event;

            if(banner && !standalone && !dismissed()){

                banner.hidden = false;

            }

        }
    );

    if(
        isIOS
        && !standalone
        && !dismissed()
        && banner
    ){

        banner.hidden = false;

    }

    install?.addEventListener('click', async () => {

        if(installPrompt){

            await installPrompt.prompt();

            await installPrompt.userChoice;

            installPrompt = null;

            banner.hidden = true;

        }else if(isIOS && iosDialog){

            iosDialog.showModal();

        }

    });

    dismiss?.addEventListener('click', () => {

        banner.hidden = true;

        try{

            sessionStorage.setItem(
                'ezy-install-dismissed',
                'yes'
            );

        }catch(error){}

    });

    document.querySelector(
        '#ezy-ios-close'
    )?.addEventListener('click', () => {

        iosDialog.close();

    });

    window.addEventListener('appinstalled', () => {

        if(banner) banner.hidden = true;

        installPrompt = null;

    });

    function updateNetworkStatus(){

        if(network){

            network.hidden = navigator.onLine;

        }

    }

    window.addEventListener(
        'online',
        updateNetworkStatus
    );

    window.addEventListener(
        'offline',
        updateNetworkStatus
    );

    updateNetworkStatus();

    if(
        'serviceWorker' in navigator
        && window.isSecureContext
    ){

        navigator.serviceWorker.register(
            '/service-worker.js',
            {scope:'/'}
        ).then(registration => {

            function showUpdate(){

                if(
                    registration.waiting
                    && navigator.serviceWorker.controller
                    && updateBanner
                ){

                    updateBanner.hidden = false;

                }

            }

            showUpdate();

            registration.addEventListener(
                'updatefound',
                () => {

                    const worker = registration.installing;

                    if(!worker) return;

                    worker.addEventListener(
                        'statechange',
                        showUpdate
                    );

                }
            );

            updateButton?.addEventListener(
                'click',
                () => {

                    registration.waiting?.postMessage({
                        type:'SKIP_WAITING'
                    });

                    updateBanner.hidden = true;

                }
            );

        }).catch(error => {

            console.error(
                'EZY PWA registration failed:',
                error
            );

        });

    }

});

