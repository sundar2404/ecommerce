from django.core.management.base import BaseCommand
from django.conf import settings
from django.core.files.base import ContentFile
from django.utils.text import slugify
import os
import io
import textwrap

from PIL import Image, ImageDraw, ImageFont

from ekartapp.models import Product, ProductImage


class Command(BaseCommand):
    help = 'Generate placeholder JPEG images for products that have no images.'

    def handle(self, *args, **options):
        media_products_dir = os.path.join(settings.MEDIA_ROOT, 'products')
        os.makedirs(media_products_dir, exist_ok=True)

        products = Product.objects.all()
        total = products.count()
        created = 0

        for product in products:
            # skip if product already has images
            if product.images.exists():
                continue

            # build image canvas
            width, height = 800, 800
            background = (240, 240, 240)
            text_color = (30, 30, 30)

            img = Image.new('RGB', (width, height), color=background)
            draw = ImageDraw.Draw(img)

            # choose font (fallback to default if truetype not available)
            try:
                font = ImageFont.truetype('arial.ttf', 40)
            except Exception:
                font = ImageFont.load_default()

            # wrap product name into multiple lines
            lines = textwrap.wrap(product.name, width=20)
            # vertical centering using textbbox for compatibility
            line_heights = []
            line_widths = []
            for line in lines:
                try:
                    bbox = draw.textbbox((0, 0), line, font=font)
                    w = bbox[2] - bbox[0]
                    h = bbox[3] - bbox[1]
                except Exception:
                    # fallback to font.getsize if textbbox unavailable
                    w, h = font.getsize(line)
                line_widths.append(w)
                line_heights.append(h)

            total_text_height = sum(line_heights) + (len(lines) - 1) * 6 if lines else 0
            current_y = (height - total_text_height) / 2

            for idx, line in enumerate(lines):
                w = line_widths[idx]
                h = line_heights[idx]
                draw.text(((width - w) / 2, current_y), line, fill=text_color, font=font)
                current_y += h + 6

            # save into memory and then Django storage
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=85)
            buffer.seek(0)

            filename = f"products/{slugify(product.name)}-{product.id.hex[:8]}.jpg"
            content = ContentFile(buffer.read())

            # create ProductImage and save file
            pi = ProductImage(product=product, alt_text=product.name, is_primary=True)
            pi.image.save(filename, content, save=True)
            pi.save()
            created += 1
            self.stdout.write(self.style.SUCCESS(f'Created placeholder for: {product.name} -> {filename}'))

        self.stdout.write(self.style.NOTICE(f'Processed {total} products, created {created} placeholder images.'))
