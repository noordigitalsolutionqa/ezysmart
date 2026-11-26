class SecurityHeadersMiddleware:

    def __init__(self, get_response):

        self.get_response = get_response

    def __call__(self, request):

        response = self.get_response(request)

        response.setdefault(
            'Permissions-Policy',
            'camera=(), microphone=(), '
            'geolocation=(), payment=()'
        )

        response.setdefault(
            'X-Content-Type-Options',
            'nosniff'
        )

        response.setdefault(
            'Content-Security-Policy-Report-Only',
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self' data:; "
            "font-src 'self'; "
            "connect-src 'self'; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "frame-ancestors 'none'; "
            "form-action 'self';"
        )

        private_prefixes = (
            '/accounts/',
            '/orders/',
            '/cart/',
            '/wishlist/',
            '/payments/',
            '/dashboard/',
            '/admin/',
            '/accounting/',
            '/inventory/',
            '/notifications/',
            '/loyalty/',
            '/assistant/',
            '/traffic-analytics/',
            '/search/analytics/'
        )

        if request.path.startswith(private_prefixes):

            response['Cache-Control'] = (
                'private, no-store, max-age=0'
            )

        return response
