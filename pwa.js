const installButton = document.getElementById('install-btn');
const updateButton = document.getElementById('update-btn');
const appStatus = document.getElementById('app-status');
let installPrompt;
let offlineReady = false;

function showConnectionStatus() {
    appStatus.textContent = offlineReady
        ? (navigator.onLine ? 'Ready for offline use.' : 'Offline - practice is available.')
        : 'Preparing offline access...';
}

function isInstalled() {
    return window.matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
}

installButton.hidden = isInstalled();
window.addEventListener('beforeinstallprompt', event => {
    event.preventDefault();
    installPrompt = event;
    installButton.hidden = false;
});
window.addEventListener('appinstalled', () => {
    installPrompt = undefined;
    installButton.hidden = true;
});
installButton.addEventListener('click', async () => {
    if (!installPrompt) {
        document.getElementById('install-help').showModal();
        return;
    }
    try {
        const prompt = installPrompt;
        installPrompt = undefined;
        await prompt.prompt();
    } catch (error) {
        console.error('Could not open app installation.', error);
        appStatus.textContent = 'Installation could not open. Use your browser menu to install the app.';
    }
});

if ('serviceWorker' in navigator && window.isSecureContext && location.protocol !== 'file:') {
    let updateWorker;
    let refreshing = false;
    navigator.serviceWorker.addEventListener('controllerchange', () => {
        if (refreshing) location.reload();
    });
    updateButton.addEventListener('click', () => {
        if (!updateWorker) return;
        refreshing = true;
        updateWorker.postMessage('SKIP_WAITING');
    });
    function offerUpdate(worker) {
        updateWorker = worker;
        updateButton.hidden = false;
    }
    showConnectionStatus();
    navigator.serviceWorker.register('./sw.js', { updateViaCache: 'none' }).then(registration => {
        if (registration.waiting) offerUpdate(registration.waiting);
        function watchWorker(worker) {
            worker.addEventListener('statechange', () => {
                if (worker.state === 'installed' && navigator.serviceWorker.controller) {
                    offerUpdate(worker);
                } else if (worker.state === 'redundant') {
                    appStatus.textContent = 'Offline installation or update failed. Reconnect and reload to try again.';
                }
            });
        }
        if (registration.installing) watchWorker(registration.installing);
        registration.addEventListener('updatefound', () => {
            if (registration.installing) watchWorker(registration.installing);
        });
        return navigator.serviceWorker.ready;
    }).then(() => {
        offlineReady = true;
        showConnectionStatus();
        window.addEventListener('online', showConnectionStatus);
        window.addEventListener('offline', showConnectionStatus);
    }).catch(error => {
        console.error('Could not enable offline access.', error);
        appStatus.textContent = 'Offline access is unavailable. Reconnect and reload to try again.';
    });
} else {
    appStatus.textContent = 'For installation and offline access, open the hosted HTTPS website in Safari, Edge, or Chrome.';
}
