import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from ekartapp.models import Product, ProductImage

ok = 0
missing = 0

for p in Product.objects.all():
    imgs = p.images.filter(is_primary=True)
    if imgs.exists():
        img = imgs.first()
        with open('image_status.txt', 'a', encoding='utf-8') as f:
            f.write(f"OK  | {p.name[:40]:40} | {img.image}\n")
        ok += 1
    else:
        with open('image_status.txt', 'a', encoding='utf-8') as f:
            f.write(f"MISSING | {p.name[:40]:40}\n")
        missing += 1

with open('image_status.txt', 'a', encoding='utf-8') as f:
    f.write(f"\nTotal OK: {ok} | Missing: {missing}\n")
