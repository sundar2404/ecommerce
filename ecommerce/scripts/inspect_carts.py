import os
import django
import sys

# Configure Django
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
sys.path.insert(0, BASE_DIR)

django.setup()

from ekartapp.models import Cart, CartItem

print('Carts:', Cart.objects.count())
print('CartItems:', CartItem.objects.count())
for ci in CartItem.objects.select_related('cart','product')[:50]:
    print(ci.id, ci.cart_id, getattr(ci.product, 'name', None), ci.quantity)
