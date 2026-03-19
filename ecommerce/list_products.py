import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from ekartapp.models import Product

products = Product.objects.all()
with open('product_list_out.txt', 'w', encoding='utf-8') as f:
    for p in products:
        f.write(f"{p.id}|{p.name}\n")
