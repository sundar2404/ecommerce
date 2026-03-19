# Quick Developer Reference - Nitec Audio Store Frontend

## Project Overview
Complete e-commerce frontend with Bootstrap 5 responsive design, neumorphic styling, and AJAX functionality.

## Directory Structure
```
ekartapp/
├── templates/ekartapp/          # Django HTML templates
│   ├── base.html                # Master template
│   ├── [11 main pages]          # Home, products, detail, cart, etc.
│   ├── includes/                # Reusable components (header, footer, product card)
│   └── account/                 # User account pages (dashboard, orders, etc.)
└── static/ekartapp/             # Static files
    ├── css/style.css            # Neumorphic design system (920 lines)
    └── js/                      # JavaScript modules
        ├── cart.js              # Cart AJAX operations
        ├── wishlist.js          # Wishlist toggle
        ├── gallery.js           # Image gallery
        └── main.js              # Utilities & form validation
```

## File Locations & Quick Links

### Template Files
| File | Location | Purpose |
|------|----------|---------|
| base.html | templates/ekartapp/ | Master template with CSS/JS imports |
| home.html | templates/ekartapp/ | Homepage with featured products |
| products.html | templates/ekartapp/ | Product listing with filters |
| product_detail.html | templates/ekartapp/ | Single product with gallery/reviews |
| cart.html | templates/ekartapp/ | Shopping cart management |
| checkout.html | templates/ekartapp/ | Shipping address & method |
| payment.html | templates/ekartapp/ | Payment method & card form |
| register.html | templates/ekartapp/ | User registration |
| login.html | templates/ekartapp/ | User login |
| order_confirmation.html | templates/ekartapp/ | Order success page |
| wishlist.html | templates/ekartapp/ | Wishlist page |
| _header.html | templates/ekartapp/includes/ | Navigation bar |
| _footer.html | templates/ekartapp/includes/ | Footer |
| _product_card.html | templates/ekartapp/includes/ | Reusable product card |
| dashboard.html | templates/ekartapp/account/ | Account overview |
| orders.html | templates/ekartapp/account/ | Order history |
| order_detail.html | templates/ekartapp/account/ | Order details |

### Static Files
| File | Location | Size | Purpose |
|------|----------|------|---------|
| style.css | static/ekartapp/css/ | 920 lines | Complete CSS design system |
| cart.js | static/ekartapp/js/ | 220 lines | Cart AJAX operations |
| wishlist.js | static/ekartapp/js/ | 70 lines | Wishlist toggle |
| gallery.js | static/ekartapp/js/ | 55 lines | Image gallery |
| main.js | static/ekartapp/js/ | 300 lines | Utilities & validation |

## Common Tasks

### Add a New Page

1. **Create template file**
```html
<!-- templates/ekartapp/new_page.html -->
{% extends "ekartapp/base.html" %}
{% load static %}

{% block title %}Page Title{% endblock %}

{% block content %}
    <!-- Your content here -->
{% endblock %}
```

2. **Add URL route** (urls.py)
```python
path('new-page/', views.new_page, name='new_page'),
```

3. **Create view** (views.py)
```python
def new_page(request):
    context = {
        'key': 'value',
    }
    return render(request, 'ekartapp/new_page.html', context)
```

### Modify CSS Styling

1. **Edit style.css** (static/ekartapp/css/)
   - Use CSS variables for colors: `var(--primary-color)`, `var(--success-color)`, etc.
   - Add component styles to respective sections
   - Keep neumorphic design consistent

2. **Add new component style**
```css
.my-component {
    background: var(--light-bg);
    border-radius: 12px;
    box-shadow: var(--shadow-md);
    padding: 1.5rem;
}
```

### Add AJAX Functionality

1. **Create view that returns JSON** (views.py)
```python
from django.http import JsonResponse

def my_ajax_endpoint(request):
    if request.is_ajax() and request.method == 'POST':
        # Process request
        return JsonResponse({
            'success': True,
            'message': 'Action completed!',
        })
```

2. **Create JavaScript function** (js/module.js)
```javascript
function myAjaxFunction(param) {
    $.ajax({
        type: 'POST',
        url: '/your-endpoint/',
        data: JSON.stringify({param: param}),
        contentType: 'application/json',
        headers: {
            'X-CSRFToken': $('[name=csrfmiddlewaretoken]').val()
        },
        success: function(response) {
            if (response.success) {
                showNotification(response.message, 'success');
            }
        }
    });
}
```

3. **Call function from template**
```html
<button onclick="myAjaxFunction('value')">Action</button>
```

### Add Form Validation

1. **Add form fields to template**
```html
<form id="my-form" class="needs-validation">
    <div class="mb-3">
        <label for="email" class="form-label">Email</label>
        <input type="email" id="email" name="email" class="form-control" required>
        <small class="form-text text-danger d-none"></small>
    </div>
</form>
```

2. **Initialize validator in JS**
```javascript
new FormValidator(document.getElementById('my-form'));
```

### Make Element Responsive

1. **Use Bootstrap grid classes**
```html
<div class="row">
    <div class="col-lg-8 col-md-6 col-sm-12">Content</div>
    <div class="col-lg-4 col-md-6 col-sm-12">Sidebar</div>
</div>
```

2. **Add media queries in CSS**
```css
@media (max-width: 768px) {
    .my-element {
        width: 100%;
        font-size: 14px;
    }
}
```

## Bootstrap Classes Quick Reference

### Grid
- `.container` - Fixed width container
- `.row` - Flex row container
- `.col-*` - Column with breakpoint (xs, sm, md, lg, xl)
- `.g-*` - Gap/spacing between columns (0-5)

### Text
- `.text-primary`, `.text-success`, `.text-danger` - Text colors
- `.text-center`, `.text-start`, `.text-end` - Text alignment
- `.fw-bold`, `.fw-normal` - Font weight
- `.fs-*` - Font size (1-6)

### Spacing
- `.m-*` - Margin (all sides)
- `.p-*` - Padding (all sides)
- `.mt-*`, `.mb-*`, `.ms-*`, `.me-*` - Directional
- `.pt-*`, `.pb-*`, `.ps-*`, `.pe-*` - Directional padding

### Display & Visibility
- `.d-none`, `.d-block`, `.d-flex` - Display
- `.d-*-none`, `.d-*-flex` - Responsive display
- `.visually-hidden` - Screen reader only
- `.opacity-*` - Opacity (0-100)

### Buttons
- `.btn` - Button base class
- `.btn-primary`, `.btn-secondary` - Button colors
- `.btn-outline-primary` - Outline variant
- `.btn-sm`, `.btn-lg` - Button sizes
- `.disabled` - Disabled state

### Forms
- `.form-control` - Input styling
- `.form-select` - Dropdown styling
- `.form-label` - Label styling
- `.is-invalid`, `.is-valid` - Validation states
- `.form-check` - Checkbox/radio styling

### Cards & Components
- `.card` - Card container
- `.card-body` - Card content
- `.badge` - Badge component
- `.alert` - Alert component
- `.nav`, `.nav-link` - Navigation

## CSS Classes Reference

### Custom Neumorphic Classes
- `.neomorph` - Main neumorphic container
- `.neomorph-light` - Lighter variant
- `.neomorph-inset` - Inset shadow variant
- `.neomorph-btn` - Neumorphic button

### Shadow Utilities
- `.shadow-sm` - Small shadow
- `.shadow-md` - Medium shadow
- `.shadow-lg` - Large shadow

### Border Radius Utilities
- `.rounded` - 4px border radius
- `.rounded-2` - 8px border radius
- `.rounded-3` - 12px border radius
- `.rounded-circle` - 50% (circle)

## JavaScript API Reference

### Cart Functions
```javascript
addToCart(productId, quantity, color)      // Add item to cart
updateCart(itemId, quantity)               // Update quantity
removeFromCart(itemId)                     // Remove from cart
applyCoupon(couponCode)                    // Apply coupon
updateCartBadge(count)                     // Update badge count
updateCartTotals(response)                 // Update totals
showNotification(message, type)            // Show notification
```

### Wishlist Functions
```javascript
toggleWishlist(productId)                  // Add/remove from wishlist
```

### Gallery Functions
```javascript
new ImageGallery(containerElement)         // Initialize gallery
gallery.selectImage(thumbnail)             // Switch image
```

### Utility Functions
```javascript
new FormValidator(formElement)             // Validate form
formatCurrency(amount)                     // Format as USD
debounce(func, delay)                      // Debounce function
copyToClipboard(text)                      // Copy to clipboard
updatePageTitle(title)                     // Update page title
reinitializeComponents()                   // Reinit AJAX content
```

## Django View Template Context Examples

### Home View
```python
{
    'featured_products': QuerySet,
    'categories': QuerySet,
    'recent_products': QuerySet,
    'bestseller_products': QuerySet,
}
```

### Product Detail View
```python
{
    'product': Product instance,
    'reviews': QuerySet,
    'related_products': QuerySet,
}
```

### Cart View
```python
{
    'cart_items': QuerySet,
    'cart_total': Decimal,
    'shipping_cost': Decimal,
    'tax_amount': Decimal,
    'discount_amount': Decimal,
}
```

### Checkout View
```python
{
    'cart_items': QuerySet,
    'shipping_methods': QuerySet,
    'saved_addresses': QuerySet,
    'cart_total': Decimal,
}
```

### Payment View
```python
{
    'order': Order instance,
    'shipping_address': ShippingAddress instance,
    'order_items': QuerySet,
}
```

### Account Dashboard View
```python
{
    'user': CustomUser instance,
    'total_orders': int,
    'total_spent': Decimal,
    'total_reviews': int,
    'wishlist_count': int,
    'recent_orders': QuerySet,
}
```

## Common Issues & Solutions

### Static Files Not Loading
```bash
# Collect static files
python manage.py collectstatic --noinput

# Check settings.py has:
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']
```

### AJAX Requests Failing
- Ensure CSRF token in template: `{% csrf_token %}`
- View returns JSON: `JsonResponse({...})`
- Check browser console for errors
- Verify URL routing in urls.py

### Template Not Found
- Check path: `ekartapp/templates/ekartapp/filename.html`
- Ensure `APP_DIRS: True` in TEMPLATES setting
- Template name must match exactly

### Form Validation Not Working
- FormValidator initialized: `new FormValidator(form)`
- Field names match validation rules
- Error containers exist in HTML

### Responsive Design Issues
- Mobile-first CSS approach
- Check media queries at 768px breakpoint
- Use Bootstrap grid properly (col-lg-*, col-md-*, etc.)
- Test on actual mobile devices

## Performance Tips

1. **Lazy Load Images**
```html
<img src="placeholder.jpg" data-src="actual.jpg" loading="lazy">
```

2. **Minimize AJAX Calls**
- Batch updates when possible
- Use debouncing for search inputs

3. **Cache Selectors**
```javascript
const btn = document.getElementById('my-btn');
btn.addEventListener('click', function() { ... });
```

4. **Use Event Delegation**
```javascript
$(document).on('click', '.product-card', function() { ... });
```

## Browser DevTools Tips

### Chrome DevTools
- **F12** - Open DevTools
- **Ctrl+Shift+J** - Open Console
- **Ctrl+Shift+M** - Toggle Mobile View
- **Ctrl+Shift+I** - Inspect Element

### Network Tab
- Monitor AJAX requests
- Check response status and data
- Verify CSRF token

### Console Tab
- Check for JavaScript errors
- Run JavaScript commands
- Debug form validation

### Device Mode
- Test responsive design
- Simulate mobile devices
- Test touch interactions

## Version Control Tips

### Git Commands
```bash
# Check status
git status

# Stage changes
git add .

# Commit changes
git commit -m "Description"

# Push to repository
git push origin main

# View changes
git diff
```

## Documentation Files

- **FRONTEND_SETUP.md** - Setup instructions and configuration
- **FRONTEND_COMPONENTS.md** - Complete component reference
- **FRONTEND_SUMMARY.md** - Overall project summary
- **This file** - Quick developer reference

## Useful Resources

- [Bootstrap 5 Documentation](https://getbootstrap.com/docs/5.0/)
- [jQuery AJAX](https://api.jquery.com/category/ajax/)
- [Django Templates](https://docs.djangoproject.com/en/stable/topics/templates/)
- [Font Awesome Icons](https://fontawesome.com/icons)
- [CSS Variables](https://developer.mozilla.org/en-US/docs/Web/CSS/--*)
- [JavaScript ES6](https://www.w3schools.com/js/js_es6.asp)

## Contact & Support

For questions about the frontend implementation:
1. Check documentation files first
2. Review code comments
3. Check template context variables
4. Test in browser DevTools
5. Check Django error logs

---

**Last Updated:** [Current Date]
**Version:** 1.0
**Status:** Production Ready
