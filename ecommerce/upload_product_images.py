"""
Script to download product images from multiple reliable free sources
and attach them to Django Product records.
"""
import os
import django
import urllib.request
import json
from pathlib import Path

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from ekartapp.models import Product, ProductImage

MEDIA_ROOT = Path(__file__).parent / 'media' / 'products'
MEDIA_ROOT.mkdir(parents=True, exist_ok=True)

# Using Unsplash Source API (free, no key needed) + other reliable sources
PRODUCT_IMAGES = {
    "iPhone 13": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a9/iPhone_13_Pro_and_iPhone_13_Pro_Max.png/440px-iPhone_13_Pro_and_iPhone_13_Pro_Max.png",
        "https://fdn2.gsmarena.com/vv/bigpic/apple-iphone-13-.jpg",
    ],
    "MI 11X Pro": [
        "https://fdn2.gsmarena.com/vv/bigpic/xiaomi-mi-11x-pro-.jpg",
        "https://i02.appmifile.com/mi-com-product/fly-birds/mi-11x-pro/pc/img1.jpg",
    ],
    "HP Pavilion 15": [
        "https://ssl-product-images.www8-hp.com/digmedialib/prodimg/lowres/c07599697.png",
        "https://fdn2.gsmarena.com/vv/bigpic/hp-laptop-15.jpg",
    ],
    "Rich Dad Poor Dad": [
        "https://upload.wikimedia.org/wikipedia/en/thumb/b/b9/Rich_Dad_Poor_Dad.jpg/220px-Rich_Dad_Poor_Dad.jpg",
    ],
    "Wings of Fire": [
        "https://upload.wikimedia.org/wikipedia/en/thumb/3/3d/Wings_of_Fire_by_APJ_Abdul_Kalam.jpg/200px-Wings_of_Fire_by_APJ_Abdul_Kalam.jpg",
    ],
    "Sony A6000": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6e/Sony_A6000_with_18-55mm.jpg/440px-Sony_A6000_with_18-55mm.jpg",
    ],
    "Samsung Galaxy A52": [
        "https://fdn2.gsmarena.com/vv/bigpic/samsung-galaxy-a52.jpg",
    ],
    "OnePlus 9 Pro": [
        "https://fdn2.gsmarena.com/vv/bigpic/oneplus-9-pro-.jpg",
    ],
    "Realme 8 Pro": [
        "https://fdn2.gsmarena.com/vv/bigpic/realme-8-pro-.jpg",
    ],
    "Canon EOS M50": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e2/Canon_EOS_M50_front.jpg/440px-Canon_EOS_M50_front.jpg",
    ],
    "Dell Inspiron 15": [
        "https://i.dell.com/sites/imagecontent/products/PublishingImages/inspiron-15-3000-laptop/laptop-inspiron-15-3511-t-black-gallery-1.jpg",
    ],
    "Lenovo IdeaPad 3": [
        "https://p3-ofp.static.pub/fes/cms/2022/08/12/6mxuzq9q3fpfynoo3dxtijqhflvhkj498640.png",
    ],
    "Cricket Bat": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1b/Cricket_bat.jpg/440px-Cricket_bat.jpg",
    ],
    "Adidas Joggers": [
        "https://assets.adidas.com/images/h_840,f_auto,q_auto,fl_lossy,c_fill,g_auto/9df650cf19a94929a516ac2401082a7f_9366/Essentials_Linear_French_Terry_Joggers_Grey_IA0005_21_model.jpg",
    ],
    "Nike Men's T-Shirt": [
        "https://static.nike.com/a/images/c_limit,w_592,f_auto/t_product_v1/e0c39c37-2f08-44da-8cb7-a53de3e8e28e/dri-fit-mens-fitness-t-shirt-WzXB8k.png",
    ],
    "Ethnic Saree": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f8/Silk_saree.jpg/440px-Silk_saree.jpg",
    ],
    "Prestige Cooker": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/9/97/Pressure_cooker.jpg/440px-Pressure_cooker.jpg",
    ],
    "Philips Mixer Grinder": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Mixer_grinder.jpg/440px-Mixer_grinder.jpg",
    ],
    "Butterfly Gas Stove": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/5/52/Gas_stove_burner.jpg/440px-Gas_stove_burner.jpg",
    ],
    "Yoga Mat": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/5/57/Yoga_mat.jpg/440px-Yoga_mat.jpg",
    ],
    "Dumbbell Set": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/a/ae/Fitness_Dumbbell.jpg/440px-Fitness_Dumbbell.jpg",
    ],
    "Badminton Racket": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/5/58/Badminton_racket_and_shuttlecock.jpg/440px-Badminton_racket_and_shuttlecock.jpg",
    ],
    "The Alchemist": [
        "https://upload.wikimedia.org/wikipedia/en/thumb/c/c4/TheAlchemist.jpg/220px-TheAlchemist.jpg",
    ],
    "Atomic Habits": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/8/80/James-clear-atomic-habits.jpg/220px-James-clear-atomic-habits.jpg",
    ],
    "The Monk Who Sold His Ferrari": [
        "https://upload.wikimedia.org/wikipedia/en/thumb/e/e5/The_Monk_Who_Sold_His_Ferrari.jpg/220px-The_Monk_Who_Sold_His_Ferrari.jpg",
    ],
    "Levi's Jeans": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/7/77/Levi_501.jpg/440px-Levi_501.jpg",
    ],
    "Black+Decker Blender": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Blender.jpg/440px-Blender.jpg",
    ],
}

# Fallback Unsplash keywords for each product (used if all URLs fail)
UNSPLASH_FALLBACK = {
    "iPhone 13": "iphone+smartphone",
    "MI 11X Pro": "smartphone+android",
    "HP Pavilion 15": "laptop+computer",
    "Rich Dad Poor Dad": "book+finance",
    "Wings of Fire": "book+reading",
    "Sony A6000": "mirrorless+camera",
    "Samsung Galaxy A52": "samsung+smartphone",
    "OnePlus 9 Pro": "smartphone+photography",
    "Realme 8 Pro": "smartphone+mobile",
    "Canon EOS M50": "camera+photography",
    "Dell Inspiron 15": "dell+laptop",
    "Lenovo IdeaPad 3": "lenovo+laptop",
    "Cricket Bat": "cricket+sport",
    "Adidas Joggers": "joggers+sportswear",
    "Nike Men's T-Shirt": "nike+tshirt+sport",
    "Ethnic Saree": "saree+indian+fashion",
    "Prestige Cooker": "pressure+cooker+kitchen",
    "Philips Mixer Grinder": "blender+mixer+kitchen",
    "Butterfly Gas Stove": "gas+stove+cooking",
    "Yoga Mat": "yoga+mat+fitness",
    "Dumbbell Set": "dumbbell+fitness+gym",
    "Badminton Racket": "badminton+racket+sport",
    "The Alchemist": "book+novel+reading",
    "Atomic Habits": "habits+book+self+help",
    "The Monk Who Sold His Ferrari": "book+motivation",
    "Levi's Jeans": "jeans+denim+fashion",
    "Black+Decker Blender": "blender+kitchen+appliance",
}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
}

def download_image(url, save_path):
    """Download an image from url to save_path. Returns True if success."""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=20) as response:
            content = response.read()
            if len(content) < 1000:  # Too small, probably not a real image
                return False
            with open(save_path, 'wb') as f:
                f.write(content)
            return True
    except Exception as e:
        print(f"    Error: {e}")
        return False

def try_download_with_fallback(product_name, ext='jpg'):
    """Try downloading from primary URLs, then Unsplash fallback."""
    urls = PRODUCT_IMAGES.get(product_name, [])
    
    for url in urls:
        url_ext = url.split('?')[0].split('.')[-1].lower()
        if url_ext in ['jpg', 'jpeg', 'png', 'webp']:
            ext = url_ext
        save_path = MEDIA_ROOT / f"temp_test.{ext}"
        print(f"  Trying: {url[:70]}...")
        if download_image(url, str(save_path)):
            return str(save_path), ext
    
    # Fallback: use Picsum (random product-ish images)
    keyword = UNSPLASH_FALLBACK.get(product_name, "product")
    fallback_url = f"https://loremflickr.com/640/640/{keyword}"
    ext = 'jpg'
    save_path = MEDIA_ROOT / f"temp_test.{ext}"
    print(f"  Trying Loremflickr fallback for: {product_name}")
    if download_image(fallback_url, str(save_path)):
        return str(save_path), ext
    
    return None, None

def run():
    products = Product.objects.all()
    success_count = 0
    fail_count = 0

    for product in products:
        name = product.name
        print(f"\nProcessing: {name}")

        ext = 'jpg'
        temp_path, ext = try_download_with_fallback(name, ext)

        if temp_path:
            # Move/rename to final path
            final_filename = f"{product.id}.{ext}"
            final_path = MEDIA_ROOT / final_filename
            os.replace(temp_path, str(final_path))
            relative_path = f"products/{final_filename}"

            # Create or update ProductImage
            existing = ProductImage.objects.filter(product=product, is_primary=True).first()
            if existing:
                existing.image = relative_path
                existing.alt_text = name
                existing.save()
                print(f"  ✓ Updated image for '{name}'")
            else:
                ProductImage.objects.create(
                    product=product,
                    image=relative_path,
                    alt_text=name,
                    is_primary=True,
                    display_order=0
                )
                print(f"  ✓ Created image for '{name}'")
            success_count += 1
        else:
            print(f"  ✗ Failed for '{name}' - skipping")
            fail_count += 1

    print(f"\n{'='*50}")
    print(f"✓ Success: {success_count} products")
    print(f"✗ Failed:  {fail_count} products")
    print(f"{'='*50}")

if __name__ == "__main__":
    run()
