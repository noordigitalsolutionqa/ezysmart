from products.models import Product

from .services import remember_product


class RecentlyViewedMiddleware:

    def __init__(self, get_response):

        self.get_response = get_response

    def __call__(self, request):

        response = self.get_response(request)

        match = getattr(
            request,
            'resolver_match',
            None
        )

        if (
            request.method == 'GET'
            and response.status_code == 200
            and match
            and match.view_name == 'products:detail'
        ):

            slug = match.kwargs.get('slug')

            if slug:

                product = Product.objects.filter(
                    slug=slug,
                    is_active=True,
                    category__is_active=True
                ).only('pk').first()

                if product:

                    remember_product(
                        request,
                        product
                    )

        return response
