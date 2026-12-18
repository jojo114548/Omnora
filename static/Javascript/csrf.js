

(function () {
    function getCookie(name) {
        const match = document.cookie.match(
            new RegExp('(?:^|; )' + name.replace(/([.$?*|{}()[\]\\/+^])/g, '\\$1') + '=([^;]*)')
        );

        return match ? decodeURIComponent(match[1]) : null;
    }

    const originalFetch = window.fetch.bind(window);

    window.fetch = function (input, init) {
        init = init || {};

        const method = (init.method || 'GET').toUpperCase();
        const isSafeMethod = method === 'GET' || method === 'HEAD' || method === 'OPTIONS';

        if (!isSafeMethod) {
            const csrfToken = getCookie('csrf_access_token');

            if (csrfToken) {
                if (init.headers instanceof Headers) {
                    init.headers.set('X-CSRF-TOKEN', csrfToken);
                } else {
                    init.headers = Object.assign({}, init.headers, {
                        'X-CSRF-TOKEN': csrfToken
                    });
                }
            }
        }

        return originalFetch(input, init);
    };
})();

