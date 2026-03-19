# Frontend Setup Guide

This guide explains how to set up and use the frontend templates and static files for the Nitec Audio Store e-commerce platform.

## Directory Structure

```
ekartapp/
├── templates/ekartapp/
│   ├── base.html                    # Master template
│   ├── home.html                    # Homepage
│   ├── products.html                # Product listing with filters
│   ├── product_detail.html          # Single product view
│   ├── cart.html                    # Shopping cart
│   ├── checkout.html                # Shipping address & method
│   ├── payment.html                 # Payment method & card info
│   ├── register.html                # User registration
│   ├── login.html                   # User login
│   ├── order_confirmation.html      # Order success page
│   ├── wishlist.html                # User wishlist
│   ├── includes/
│   │   ├── _header.html             # Navigation header
│   │   ├── _footer.html             # Footer
│   │   └── _product_card.html       # Reusable product card
│   └── account/
│       ├── dashboard.html           # User account dashboard
│       ├── orders.html              # User order history
│       └── order_detail.html        # Order details page
│
└── static/ekartapp/
    ├── css/
    │   └── style.css                # Neumorphic design system
    └── js/
        ├── cart.js                  # Shopping cart AJAX
        ├── wishlist.js              # Wishlist AJAX
        ├── gallery.js               # Product image gallery
        └── main.js                  # Utilities & form validation
```

## Features

### 1. Bootstrap 5 Responsive Design
- Mobile-first responsive grid system
- Responsive breakpoints: xs, sm (576px), md (768px), lg (992px), xl (1200px)
- Bootstrap components: Navigation, Cards, Forms, Alerts, Badges
- Font Awesome 6.4.0 icons throughout

### 2. Neumorphic UI Styling
- Custom CSS design system with variables for colors, shadows, spacing
- Neumorphic components: buttons, cards, forms, containers
- Soft shadow effects (light/dark variants)
- Smooth hover and active states
- Rounded corners with consistent radius values

### 3. AJAX Functionality
- **Cart Operations**:
  - Add to cart with quantity and color selection
  - Update cart item quantity
  - Remove cart items with confirmation
  - Apply coupon codes with discount calculation
  - Dynamic cart badge updates

- **Wishlist Operations**:
  - Add/remove products from wishlist
  - Toggle heart icon with smooth animation
  - Authentication check with login redirect

- **Image Gallery**:
  - Thumbnail selection with main image update
  - Lazy loading with IntersectionObserver
  - Smooth fade transitions between images

### 4. Form Validation
- Client-side validation with real-time feedback
- Field types: email, phone, password, text
- Error display below form fields
- Password requirements validation
- Server-side validation (backend)

### 5. Image Galleries
- Product detail page with thumbnail selection
- Main image display with zoom on hover
- Lazy loading for performance
- Multiple images per product support

### 6. Mobile-Friendly Responsive Layouts
- Responsive navigation with mobile toggle
- Vertical stack layouts on mobile
- Adjusted grid columns for smaller screens
- Touch-friendly buttons and inputs
- Responsive tables with wrapper div

### 7. Context Variable Integration
Templates expect these context variables from views:

**Home Page (home.html)**:
- `featured_products`: QuerySet of featured Product objects
- `categories`: QuerySet of Category objects
- `recent_products`: QuerySet of recent products

**Products Page (products.html)**:
- `products`: QuerySet of Product objects with pagination
- `categories`: QuerySet for filter dropdown
- `brands`: QuerySet for brand filter dropdown
- `applied_filters`: Dict of active filters

**Product Detail (product_detail.html)**:
- `product`: Product instance with relations
- `reviews`: QuerySet of approved ProductReview objects
- `related_products`: QuerySet of related products

**Cart (cart.html)**:
- `cart_items`: CartItem QuerySet with product relations
- `cart_total`: Calculated cart subtotal

**Checkout (checkout.html)**:
- `cart_items`: CartItem QuerySet
- `shipping_methods`: QuerySet of ShippingMethod objects
- `saved_addresses`: QuerySet of user's addresses

**Payment (payment.html)**:
- `order`: Order instance (created from checkout)
- `shipping_address`: ShippingAddress instance

**Account Dashboard (account/dashboard.html)**:
- `user`: CustomUser instance
- `total_orders`: Integer count
- `total_spent`: Decimal total
- `total_reviews`: Integer count
- `wishlist_count`: Integer count
- `recent_orders`: QuerySet of recent orders

**Account Orders (account/orders.html)**:
- `orders`: QuerySet of user's orders

**Order Detail (account/order_detail.html)**:
- `order`: Order instance with items and address

## Setup Instructions

### 1. Install Dependencies
```bash
pip install django pillow
```

### 2. Configure Django Settings
Ensure `ecommerce/settings.py` has:

```python
# Templates
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # Optional: root templates
        'APP_DIRS': True,  # Enables ekartapp/templates/ lookup
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# Static Files
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Media Files
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

### 3. Collect Static Files
```bash
python manage.py collectstatic --noinput
```

### 4. Create Database Tables
```bash
python manage.py migrate
```

### 5. Create Superuser
```bash
python manage.py createsuperuser
```

### 6. Run Development Server
```bash
python manage.py runserver
```

Visit `http://localhost:8000/` to see the home page.

## URL Routes

Configure these URLs in your app URLs. Example (`ekartapp/urls.py`):

```python
urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.product_list, name='product_list'),
    path('products/<slug:slug>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/coupon/', views.apply_coupon, name='apply_coupon'),
    path('checkout/', views.checkout, name='checkout'),
    path('payment/', views.payment, name='payment'),
    path('order/confirmation/', views.order_confirmation, name='order_confirmation'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('wishlist/add/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('account/', views.account_dashboard, name='account'),
    path('account/orders/', views.account_orders, name='account_orders'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
```

## AJAX Implementation

All AJAX requests use jQuery. The backend should return JSON responses:

### Add to Cart
```javascript
// Request
POST /cart/add/5/ with data: {quantity: 1, color: "Red"}

// Response
{
    "success": true,
    "cart_count": 5,
    "message": "Product added to cart!"
}
```

### Wishlist Toggle
```javascript
// Request
POST /wishlist/add/ with data: {product_id: 5}

// Response
{
    "success": true,
    "in_wishlist": true,
    "message": "Added to wishlist!"
}
```

### Update Cart
```javascript
// Request
POST /cart/update/item_id/ with data: {quantity: 2}

// Response
{
    "success": true,
    "subtotal": 150.00,
    "tax": 15.00,
    "total": 165.00,
    "discount": 0.00
}
```

## CSS Classes & Components

### Neumorphic Classes
- `.neomorph`: Main neumorphic container
- `.neomorph-light`: Lighter variant
- `.neomorph-inset`: Inset shadow effect
- `.neomorph-btn`: Neumorphic button

### Form Classes
- `.form-control`: Text input styling
- `.form-select`: Dropdown styling
- `.is-invalid`: Error state styling

### Utility Classes
- `.text-primary`, `.text-success`, `.text-danger`: Text colors
- `.bg-light`, `.bg-dark`: Background colors
- `.shadow-sm`, `.shadow-md`, `.shadow-lg`: Shadow utilities
- `.rounded-3`: Bootstrap rounded corners

## JavaScript Functions

### cart.js
```javascript
addToCart(productId, quantity, selectedColor)
updateCart(itemId, quantity)
removeFromCart(itemId)
applyCoupon(couponCode)
updateCartBadge(count)
updateCartTotals(response)
showNotification(message, type)
```

### wishlist.js
```javascript
toggleWishlist(productId)
```

### gallery.js
```javascript
new ImageGallery(containerElement)
// Methods: init(), selectImage(thumbnail)
```

### main.js
```javascript
new FormValidator(formElement)
formatCurrency(amount)
debounce(func, delay)
copyToClipboard(text)
updatePageTitle(newTitle)
reinitializeComponents()
showNotification(message, type)  // Shared with cart.js
```

## Customization

### Colors
Edit CSS variables in `style.css`:
```css
:root {
    --primary-color: #007bff;
    --secondary-color: #6c757d;
    --success-color: #28a745;
    --danger-color: #dc3545;
    --warning-color: #ffc107;
    --info-color: #17a2b8;
}
```

### Typography
Bootstrap uses system fonts by default. To add custom fonts:
```html
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap" rel="stylesheet">
```

Then in CSS:
```css
body {
    font-family: 'Poppins', sans-serif;
}
```

### Shadows
Adjust neumorphic shadows in CSS variables:
```css
--shadow-sm: 0 2px 4px rgba(0, 0, 0, 0.1);
--shadow-md: 0 4px 8px rgba(0, 0, 0, 0.15);
--shadow-lg: 0 8px 16px rgba(0, 0, 0, 0.2);
```

## Production Considerations

1. **Minify CSS & JavaScript**: Use webpack or Django Compress
2. **Image Optimization**: Use WebP format with fallbacks
3. **CDN**: Host static files on CloudFront or similar
4. **Caching**: Configure browser caching headers
5. **CSRF Protection**: Ensure CSRF token is in all AJAX requests
6. **Security Headers**: Add X-Frame-Options, X-Content-Type-Options, etc.
7. **SSL/TLS**: Always use HTTPS in production
8. **Email**: Configure proper email backend (SendGrid, AWS SES, etc.)

## Troubleshooting

### Static Files Not Loading
1. Run `python manage.py collectstatic`
2. Check `STATIC_URL` and `STATIC_ROOT` in settings
3. Verify file paths are correct

### AJAX Requests Failing
1. Check CSRF token in template: `{% csrf_token %}`
2. Verify view returns JSON: `return JsonResponse({...})`
3. Check browser console for JavaScript errors

### Templates Not Found
1. Ensure `APP_DIRS: True` in TEMPLATES setting
2. Verify directory structure: `ekartapp/templates/ekartapp/`
3. Check template file names and extensions

### Forms Not Validating
1. Ensure FormValidator is initialized: `new FormValidator(form)`
2. Check field name attributes match validation rules
3. Verify error message containers exist

## Support

For issues with Django, see [Django Documentation](https://docs.djangoproject.com/)
For Bootstrap help, see [Bootstrap Documentation](https://getbootstrap.com/docs/)
For Font Awesome icons, see [Font Awesome](https://fontawesome.com/)
