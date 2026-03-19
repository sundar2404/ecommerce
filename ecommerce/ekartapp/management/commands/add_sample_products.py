from django.core.management.base import BaseCommand
from ekartapp.models import Category, Brand, Product

class Command(BaseCommand):
    help = 'Add sample Indian products to the database'

    def handle(self, *args, **options):
        # Create categories
        categories_data = [
            {'name': 'Electronics', 'description': 'Phones, Laptops, Gadgets'},
            {'name': 'Books', 'description': 'Educational and Fiction Books'},
            {'name': 'Clothing', 'description': 'T-Shirts, Jeans, Sarees'},
            {'name': 'Home & Kitchen', 'description': 'Kitchen appliances and home decor'},
            {'name': 'Sports', 'description': 'Sports equipment and fitness gear'},
        ]
        
        categories = {}
        for cat_data in categories_data:
            cat, _ = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description'], 'is_active': True}
            )
            categories[cat_data['name']] = cat
        
        # Create brands
        brands_data = [
            'Samsung', 'Apple', 'OnePlus', 'Realme', 'MI', 'Sony',
            'Canon', 'Philips', 'Prestige', 'Black+Decker', 'Nike', 'Adidas'
        ]
        
        brands = {}
        for brand_name in brands_data:
            brand, _ = Brand.objects.get_or_create(name=brand_name)
            brands[brand_name] = brand
        
        # Sample products data
        products_data = [
            # Electronics - Phones
            {
                'name': 'Samsung Galaxy A52',
                'slug': 'samsung-galaxy-a52',
                'description': '6.5" AMOLED Display, 90Hz Refresh Rate, 5G Ready',
                'price': 24999,
                'category': 'Electronics',
                'brand': 'Samsung',
                'is_featured': True,
                'is_bestseller': True,
                'average_rating': 4.5,
            },
            {
                'name': 'OnePlus 9 Pro',
                'slug': 'oneplus-9-pro',
                'description': 'Snapdragon 888, 120Hz Display, 48MP Camera',
                'price': 64999,
                'category': 'Electronics',
                'brand': 'OnePlus',
                'is_featured': True,
                'is_bestseller': True,
                'average_rating': 4.6,
            },
            {
                'name': 'Realme 8 Pro',
                'slug': 'realme-8-pro',
                'description': '108MP Camera, 50W Fast Charging, 6.4" Display',
                'price': 16999,
                'category': 'Electronics',
                'brand': 'Realme',
                'is_featured': True,
                'average_rating': 4.3,
            },
            {
                'name': 'MI 11X Pro',
                'slug': 'mi-11x-pro',
                'description': 'Snapdragon 888, 120Hz AMOLED, Triple Camera',
                'price': 39999,
                'category': 'Electronics',
                'brand': 'MI',
                'is_featured': False,
                'is_bestseller': True,
                'average_rating': 4.4,
            },
            {
                'name': 'iPhone 13',
                'slug': 'iphone-13',
                'description': 'A15 Bionic, 6.1" Super Retina XDR Display',
                'price': 69999,
                'category': 'Electronics',
                'brand': 'Apple',
                'is_featured': False,
                'is_bestseller': True,
                'average_rating': 4.7,
            },
            
            # Electronics - Laptops
            {
                'name': 'Lenovo IdeaPad 3',
                'slug': 'lenovo-ideapad-3',
                'description': 'Intel Core i5, 8GB RAM, 256GB SSD, 15.6" FHD',
                'price': 39999,
                'category': 'Electronics',
                'brand': 'Lenovo',
                'is_featured': True,
                'average_rating': 4.2,
            },
            {
                'name': 'HP Pavilion 15',
                'slug': 'hp-pavilion-15',
                'description': 'AMD Ryzen 5, 16GB RAM, 512GB SSD, Backlit Keyboard',
                'price': 54999,
                'category': 'Electronics',
                'brand': 'HP',
                'is_featured': False,
                'is_bestseller': True,
                'average_rating': 4.4,
            },
            {
                'name': 'Dell Inspiron 15',
                'slug': 'dell-inspiron-15',
                'description': 'Intel Core i7, 16GB RAM, 512GB SSD, FHD Display',
                'price': 59999,
                'category': 'Electronics',
                'brand': 'Dell',
                'is_featured': True,
                'is_bestseller': False,
                'average_rating': 4.5,
            },
            
            # Electronics - Cameras
            {
                'name': 'Canon EOS M50',
                'slug': 'canon-eos-m50',
                'description': '24MP Sensor, 4K Video, Dual Pixel Autofocus',
                'price': 59990,
                'category': 'Electronics',
                'brand': 'Canon',
                'is_featured': True,
                'average_rating': 4.6,
            },
            {
                'name': 'Sony A6000',
                'slug': 'sony-a6000',
                'description': '24.3MP APS-C Sensor, 425 Phase-Detection Points',
                'price': 54990,
                'category': 'Electronics',
                'brand': 'Sony',
                'is_featured': False,
                'average_rating': 4.5,
            },
            
            # Books
            {
                'name': 'The Monk Who Sold His Ferrari',
                'slug': 'monk-who-sold-ferrari',
                'description': 'Self-help and motivational book by Robin Sharma',
                'price': 299,
                'category': 'Books',
                'brand': 'Penguin',
                'is_featured': True,
                'is_bestseller': True,
                'average_rating': 4.6,
            },
            {
                'name': 'Atomic Habits',
                'slug': 'atomic-habits',
                'description': 'Build Better Habits by James Clear',
                'price': 499,
                'category': 'Books',
                'brand': 'Penguin',
                'is_featured': True,
                'is_bestseller': True,
                'average_rating': 4.7,
            },
            {
                'name': 'The Alchemist',
                'slug': 'the-alchemist',
                'description': 'Classic Novel by Paulo Coelho',
                'price': 299,
                'category': 'Books',
                'brand': 'Harper Collins',
                'is_featured': True,
                'average_rating': 4.5,
            },
            {
                'name': 'Rich Dad Poor Dad',
                'slug': 'rich-dad-poor-dad',
                'description': 'Financial education by Robert Kiyosaki',
                'price': 399,
                'category': 'Books',
                'brand': 'Plata',
                'is_featured': False,
                'is_bestseller': True,
                'average_rating': 4.4,
            },
            {
                'name': 'Wings of Fire',
                'slug': 'wings-of-fire',
                'description': 'Autobiography of Abdul Kalam',
                'price': 199,
                'category': 'Books',
                'brand': 'Penguin',
                'is_featured': False,
                'is_bestseller': True,
                'average_rating': 4.6,
            },
            
            # Clothing
            {
                'name': 'Nike Men\'s T-Shirt',
                'slug': 'nike-mens-tshirt',
                'description': 'Cotton Blend, Comfortable Fit, Multiple Colors',
                'price': 1299,
                'category': 'Clothing',
                'brand': 'Nike',
                'is_featured': True,
                'average_rating': 4.3,
            },
            {
                'name': 'Adidas Joggers',
                'slug': 'adidas-joggers',
                'description': 'Comfortable fit, Moisture-wicking, S-XL Sizes',
                'price': 2499,
                'category': 'Clothing',
                'brand': 'Adidas',
                'is_featured': True,
                'average_rating': 4.4,
            },
            {
                'name': 'Levi\'s Jeans',
                'slug': 'levis-jeans',
                'description': 'Classic Denim, Perfect Fit, All Sizes Available',
                'price': 2999,
                'category': 'Clothing',
                'brand': 'Levi\'s',
                'is_featured': False,
                'is_bestseller': True,
                'average_rating': 4.5,
            },
            {
                'name': 'Ethnic Saree',
                'slug': 'ethnic-saree',
                'description': 'Traditional Design, Cotton Silk, 6 Yards',
                'price': 999,
                'category': 'Clothing',
                'brand': 'Chanderi',
                'is_featured': True,
                'average_rating': 4.6,
            },
            
            # Home & Kitchen
            {
                'name': 'Prestige Cooker',
                'slug': 'prestige-cooker',
                'description': '5L Capacity, Safety Features, Stainless Steel',
                'price': 1999,
                'category': 'Home & Kitchen',
                'brand': 'Prestige',
                'is_featured': True,
                'is_bestseller': True,
                'average_rating': 4.5,
            },
            {
                'name': 'Philips Mixer Grinder',
                'slug': 'philips-mixer-grinder',
                'description': '1000W Power, 3 Jars, 2 Year Warranty',
                'price': 3999,
                'category': 'Home & Kitchen',
                'brand': 'Philips',
                'is_featured': True,
                'average_rating': 4.4,
            },
            {
                'name': 'Black+Decker Blender',
                'slug': 'black-decker-blender',
                'description': 'Powerful Blending, Multiple Speed Options',
                'price': 2499,
                'category': 'Home & Kitchen',
                'brand': 'Black+Decker',
                'is_featured': False,
                'average_rating': 4.3,
            },
            {
                'name': 'Butterfly Gas Stove',
                'slug': 'butterfly-gas-stove',
                'description': '2 Burner, Stainless Steel, Crystal Glass Top',
                'price': 5999,
                'category': 'Home & Kitchen',
                'brand': 'Butterfly',
                'is_featured': True,
                'is_bestseller': True,
                'average_rating': 4.6,
            },
            
            # Sports
            {
                'name': 'Yoga Mat',
                'slug': 'yoga-mat',
                'description': 'Non-Slip, 6mm Thick, Multiple Colors',
                'price': 799,
                'category': 'Sports',
                'brand': 'SportFit',
                'is_featured': True,
                'average_rating': 4.2,
            },
            {
                'name': 'Dumbbell Set',
                'slug': 'dumbbell-set',
                'description': '5KG-25KG with Rack, Rubber Coated',
                'price': 4999,
                'category': 'Sports',
                'brand': 'Fitness',
                'is_featured': True,
                'is_bestseller': True,
                'average_rating': 4.4,
            },
            {
                'name': 'Cricket Bat',
                'slug': 'cricket-bat',
                'description': 'English Willow, Professional Grade',
                'price': 2999,
                'category': 'Sports',
                'brand': 'MRF',
                'is_featured': False,
                'average_rating': 4.5,
            },
            {
                'name': 'Badminton Racket',
                'slug': 'badminton-racket',
                'description': 'Carbon Fiber, Lightweight, Durable Strings',
                'price': 1599,
                'category': 'Sports',
                'brand': 'Yonex',
                'is_featured': True,
                'average_rating': 4.3,
            },
        ]
        
        # Add products to database
        created_count = 0
        for idx, product_data in enumerate(products_data, 1):
            category = categories[product_data['category']]
            brand = brands.get(product_data['brand'])
            
            # Generate unique SKU
            sku = f"SKU-{category.name[:3].upper()}-{str(idx).zfill(4)}"
            
            product, created = Product.objects.get_or_create(
                slug=product_data['slug'],
                defaults={
                    'name': product_data['name'],
                    'description': product_data['description'],
                    'price': product_data['price'],
                    'category': category,
                    'brand': brand,
                    'is_featured': product_data.get('is_featured', False),
                    'is_bestseller': product_data.get('is_bestseller', False),
                    'average_rating': product_data.get('average_rating', 4.0),
                    'stock_quantity': 100,
                    'is_active': True,
                    'sku': sku,
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created: {product.name}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'\n✓ Successfully added {created_count} products!')
        )
