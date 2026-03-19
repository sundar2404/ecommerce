import traceback

from django.core.management.base import BaseCommand
from django.test import RequestFactory
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.auth.models import AnonymousUser

from ekartapp.views import add_to_cart_view


class Command(BaseCommand):
    help = 'Debug add_to_cart_view by invoking it and printing traceback on error'

    def add_arguments(self, parser):
        parser.add_argument('product_id', type=str, help='Product UUID to add')

    def handle(self, *args, **options):
        product_id = options['product_id']
        rf = RequestFactory()
        req = rf.post(f'/cart/add/{product_id}/', content_type='application/json', data='{}')

        # Ensure session middleware attaches a session
        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(req)
        req.session.save()

        # attach anonymous user (RequestFactory doesn't include authentication middleware)
        req.user = AnonymousUser()

        try:
            response = add_to_cart_view(req, product_id)
            self.stdout.write(f'Response status: {getattr(response, "status_code", "? ")}, content: {getattr(response, "content", "")}')
        except Exception as e:
            self.stdout.write('Exception raised when calling add_to_cart_view:')
            traceback.print_exc()
