import os
import urllib.request
import urllib.parse

from django.core.management.base import BaseCommand
from django.conf import settings

from ekartapp.models import Product, ProductImage


class Command(BaseCommand):
    help = 'Download specific images for products using predefined URLs and attach them as ProductImage'

    def handle(self, *args, **options):
        # Mapping of product names to their image URLs
        product_images = {
            'Ethnic Saree': 'https://www.thethreadweavers.in/cdn/shop/products/VibrantOrange.jpg?v=1627957681',
            'Adidas Joggers': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT-BuRW42QPSCYMlqnqw4IkALzmB1Ilt6IPLg&s',
            'Nike Men\'s T-Shirt': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQGOlrvoPp72Ae1Tk1BSAtYARIjziWv4bUHBQ&s',
            'Badminton Racket': 'https://www.amazon.in/Hulk-Badminton-Racket-Set-STARTER/dp/B0BRKXZ75P',
            'Dumbbell Set': 'https://images.aasaan.shop/stores/b3412024/products/product_images/product_1750162759651.jpeg',
            'Yoga Mat': 'https://bionmart.in/cdn/shop/files/p1_3abc1151-e4e1-49f2-93ed-45d6bd7e4cc8.png?v=1709892038&width=1946',
            'Butterfly Gas Stove': 'https://m.media-amazon.com/images/I/61WNpMdiTZL.jpg',
            'Prestige Cooker': 'https://www.silkrute.com/images/detailed/2021/514M_UZ5bhL.jpg',
            'Levi\'s Jeans': 'https://cdn-images.farfetch-contents.com/18/58/89/44/18588944_40146949_600.jpg',
            'Cricket Bat': 'https://www.cielsports.in/cdn/shop/files/killer-edition-hard-tennis-bat-three-profiles-side-front-back.png?v=1746327961',
            'Black+Decker Blender': 'https://www.bombayelectronics.com/cdn/shop/products/black-and-decker-bx600g-blender-with-grinder-220-volts.jpg?v=1487415669',
            'Philips Mixer Grinder': 'https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTpp-6XsuZ8QXtuS1Flzm25j1GFuIcYH_Zfpg&s',
        }

        media_root = settings.MEDIA_ROOT
        base_dir = os.path.join(media_root, 'products')
        os.makedirs(base_dir, exist_ok=True)

        count = 0

        for product_name, image_url in product_images.items():
            try:
                # Find the product by name
                product = Product.objects.filter(name=product_name).first()
                if not product:
                    self.stderr.write(f'Product "{product_name}" not found')
                    continue

                # Delete existing images for this product
                if product.images.exists():
                    product.images.all().delete()
                    self.stdout.write(f'Replacing images for {product_name}')

                # Create product directory
                product_dir = os.path.join(base_dir, str(product.id))
                os.makedirs(product_dir, exist_ok=True)
                filename = os.path.join(product_dir, 'primary.jpg')

                # Download the image
                with urllib.request.urlopen(image_url, timeout=15) as resp:
                    data = resp.read()

                # Save the image
                with open(filename, 'wb') as f:
                    f.write(data)

                # Create ProductImage
                rel_path = os.path.relpath(filename, media_root).replace('\\', '/')
                img = ProductImage.objects.create(
                    product=product,
                    image=rel_path,
                    alt_text=product.name,
                    is_primary=True,
                )
                count += 1
                self.stdout.write(self.style.SUCCESS(f'Added image for {product.name}'))

            except Exception as e:
                self.stderr.write(f'Failed for {product_name}: {e}')

        self.stdout.write(self.style.SUCCESS(f'Done. Images added: {count}'))
