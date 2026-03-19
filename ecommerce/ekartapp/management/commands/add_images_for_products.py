import os
import urllib.request
import urllib.parse

from django.core.management.base import BaseCommand
from django.conf import settings

from ekartapp.models import Product, ProductImage


class Command(BaseCommand):
    help = 'Download placeholder images for products without images and attach them as ProductImage'

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=0, help='Limit number of products to process (0 = all)')

    def handle(self, *args, **options):
        limit = options.get('limit') or 0
        qs = Product.objects.all().order_by('-created_at')
        count = 0

        if limit > 0:
            qs = qs[:limit]

        media_root = settings.MEDIA_ROOT
        base_dir = os.path.join(media_root, 'products')
        os.makedirs(base_dir, exist_ok=True)

        for product in qs:
            # Skip products that already have images
            if product.images.exists():
                continue

            # Use picsum.photos seeded by product id for stable placeholder
            seed = urllib.parse.quote(str(product.id))
            url = f'https://picsum.photos/seed/{seed}/800/800'

            product_dir = os.path.join(base_dir, str(product.id))
            os.makedirs(product_dir, exist_ok=True)
            filename = os.path.join(product_dir, 'primary.jpg')

            try:
                with urllib.request.urlopen(url, timeout=15) as resp:
                    data = resp.read()

                with open(filename, 'wb') as f:
                    f.write(data)

                # Create ProductImage pointing to the saved file
                rel_path = os.path.relpath(filename, media_root).replace('\\', '/')
                img = ProductImage.objects.create(
                    product=product,
                    image=rel_path,
                    alt_text=product.name,
                    is_primary=True,
                )
                count += 1
                self.stdout.write(self.style.SUCCESS(f'Added image for {product.name} ({product.id})'))
            except Exception as e:
                self.stderr.write(f'Failed for {product.name} ({product.id}): {e}')

        self.stdout.write(self.style.SUCCESS(f'Done. Images added: {count}'))
