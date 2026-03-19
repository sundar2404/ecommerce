from django.core.management.base import BaseCommand
from django.conf import settings
from django.core.files.base import ContentFile
from django.utils.text import slugify
import os
import io
import urllib.request
import urllib.error

from ekartapp.models import Product, ProductImage


class Command(BaseCommand):
    help = 'Fetch royalty-free images from Unsplash Source for products that have no images.'

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=0, help='Maximum number of products to process (0 = all)')

    def handle(self, *args, **options):
        limit = options.get('limit', 0) or 0
        media_products_dir = os.path.join(settings.MEDIA_ROOT, 'products')
        os.makedirs(media_products_dir, exist_ok=True)

        qs = Product.objects.all()
        if limit > 0:
            qs = qs[:limit]

        processed = 0
        created = 0

        for product in qs:
            if product.images.exists():
                continue

            query = urllib.parse.quote_plus(product.name)
            url = f'https://source.unsplash.com/800x800/?{query}'

            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = resp.read()

                if not data:
                    self.stdout.write(self.style.WARNING(f'No data for {product.name}'))
                    continue

                filename = f"products/{slugify(product.name)}-{product.id.hex[:8]}.jpg"
                content = ContentFile(data)

                pi = ProductImage(product=product, alt_text=product.name, is_primary=True)
                pi.image.save(filename, content, save=True)
                pi.save()
                created += 1
                self.stdout.write(self.style.SUCCESS(f'Fetched image for: {product.name} -> {filename}'))

            except urllib.error.HTTPError as e:
                self.stdout.write(self.style.ERROR(f'HTTPError for {product.name}: {e.code}'))
            except urllib.error.URLError as e:
                self.stdout.write(self.style.ERROR(f'URLError for {product.name}: {e.reason}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error for {product.name}: {e}'))

            processed += 1

        self.stdout.write(self.style.NOTICE(f'Processed {processed} products, created {created} images.'))
