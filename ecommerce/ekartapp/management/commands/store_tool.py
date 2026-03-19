from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = 'Store admin CLI: list_products, add_product, list_carts, show_cart'

    def add_arguments(self, parser):
        parser.add_argument('action', type=str, help='Action to perform: list_products|add_product|list_carts|show_cart')

        # add_product options
        parser.add_argument('--name', type=str, help='Product name')
        parser.add_argument('--price', type=float, help='Product price')
        parser.add_argument('--sku', type=str, help='Product SKU')
        parser.add_argument('--category', type=str, help='Category name')
        parser.add_argument('--brand', type=str, help='Brand name')
        parser.add_argument('--stock', type=int, help='Stock quantity', default=0)

        # show_cart option
        parser.add_argument('--cart-id', type=str, help='Cart id (UUID) to show')

    def handle(self, *args, **options):
        action = options.get('action')

        if action == 'list_products':
            return self.list_products()

        if action == 'add_product':
            return self.add_product(options)

        if action == 'list_carts':
            return self.list_carts()

        if action == 'show_cart':
            cart_id = options.get('cart_id')
            if not cart_id:
                raise CommandError('Please provide --cart-id for show_cart')
            return self.show_cart(cart_id)

        raise CommandError(f'Unknown action: {action}')

    def list_products(self):
        from ekartapp.models import Product

        qs = Product.objects.all().order_by('-created_at')[:200]
        if not qs:
            self.stdout.write('No products found')
            return

        self.stdout.write('Products:')
        for p in qs:
            cat = p.category.name if p.category else '—'
            brand = p.brand.name if p.brand else '—'
            self.stdout.write(f'- {p.id} | {p.name} | ₹{p.price} | stock={p.stock_quantity} | sku={p.sku} | category={cat} | brand={brand}')

    def add_product(self, options):
        from ekartapp.models import Product, Category, Brand

        name = options.get('name') or input('Product name: ').strip()
        price = options.get('price')
        if price is None:
            price = float(input('Price (e.g. 499.99): ').strip() or 0)
        sku = options.get('sku') or input('SKU (unique): ').strip()
        category_name = options.get('category') or input('Category (optional): ').strip() or None
        brand_name = options.get('brand') or input('Brand (optional): ').strip() or None
        stock = options.get('stock') or int(input('Stock quantity (0): ').strip() or 0)

        # category
        category = None
        if category_name:
            category, _ = Category.objects.get_or_create(name=category_name, defaults={'slug': category_name.replace(' ', '-').lower()})

        brand = None
        if brand_name:
            brand, _ = Brand.objects.get_or_create(name=brand_name, defaults={'slug': brand_name.replace(' ', '-').lower()})

        product = Product.objects.create(
            name=name,
            price=price,
            sku=sku,
            category=category,
            brand=brand,
            stock_quantity=stock,
            description=name,
        )

        self.stdout.write(self.style.SUCCESS(f'Created product {product.id} — {product.name}'))

    def list_carts(self):
        from ekartapp.models import Cart

        qs = Cart.objects.all().order_by('-updated_at')[:100]
        if not qs:
            self.stdout.write('No carts found')
            return

        self.stdout.write('Carts:')
        for c in qs:
            user = c.user.email if c.user else f'session:{c.session_key[:8] if c.session_key else "—"}'
            item_count = c.get_item_count()
            subtotal = c.subtotal
            self.stdout.write(f'- {c.id} | {user} | items={item_count} | subtotal=₹{subtotal}')

    def show_cart(self, cart_id):
        from ekartapp.models import Cart
        try:
            cart = Cart.objects.get(id=cart_id)
        except Cart.DoesNotExist:
            raise CommandError('Cart not found')

        self.stdout.write(f'Cart {cart.id} — user={cart.user.email if cart.user else cart.session_key} | subtotal=₹{cart.subtotal}')
        for item in cart.items.all():
            self.stdout.write(f' - {item.product.name} | qty={item.quantity} | price=₹{item.price_at_add} | subtotal=₹{item.get_subtotal()}')
