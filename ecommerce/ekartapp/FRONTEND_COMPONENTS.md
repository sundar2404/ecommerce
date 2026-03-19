# Nitec Audio Store - Frontend Components Reference

## Overview
This document provides a complete reference for all frontend templates, components, and features implemented for the Nitec Audio Store e-commerce platform.

## Table of Contents
1. [Master Template](#master-template)
2. [Layout Components](#layout-components)
3. [Page Templates](#page-templates)
4. [Static Files](#static-files)
5. [JavaScript Modules](#javascript-modules)
6. [Form Integration](#form-integration)

---

## Master Template

### base.html (120 lines)
The master template that all other templates extend from.

**Features:**
- HTML5 semantic structure
- Bootstrap 5.3.0 CDN integration
- Font Awesome 6.4.0 icon library
- Custom CSS import (style.css)
- Django message framework display
- Navigation and footer includes
- Main content block
- jQuery 3.6.0 for AJAX
- Custom JavaScript module imports
- CSRF token for AJAX requests

**Blocks:**
- `{% block title %}`: Page title
- `{% block content %}`: Main page content

**Template Tags:**
- `{% include "ekartapp/includes/_header.html" %}`: Navigation
- `{% include "ekartapp/includes/_footer.html" %}`: Footer
- `{% csrf_token %}`: Security token

**Sample Usage:**
```html
{% extends "ekartapp/base.html" %}
{% block title %}Page Title{% endblock %}
{% block content %}
    <!-- Page content -->
{% endblock %}
```

---

## Layout Components

### includes/_header.html (90 lines)
Navigation header with responsive mobile menu.

**Features:**
- Sticky navbar with Bootstrap
- Brand logo with icon (Nitec Audio)
- Responsive navigation links
- Mobile hamburger toggle
- Search form with icon
- Cart icon with dynamic badge count
- Wishlist link (authenticated users only)
- User dropdown menu (authenticated) or Login/Register buttons
- Active page highlighting

**Navigation Links:**
- Home (`/`)
- Products (`/products/`)
- About (placeholder)
- Contact (placeholder)

**User Menu Options:**
- View Account (`/account/`)
- My Orders (`/account/orders/`)
- My Wishlist (`/wishlist/`)
- Logout

**Search Features:**
- Product search form
- Search icon button

---

### includes/_footer.html (80 lines)
Footer with company information and links.

**Sections:**
1. **Company Info**
   - Logo
   - Company description
   - Social media links (placeholder)

2. **Quick Links**
   - Home
   - Products
   - About Us
   - Contact Us

3. **Customer Service**
   - Help Center
   - FAQs
   - Shipping Info
   - Returns Policy

4. **Contact Information**
   - Email address
   - Phone number
   - Address (placeholder)

5. **Security & Trust**
   - SSL certificate badge
   - Copyright notice

---

### includes/_product_card.html (100 lines)
Reusable component for displaying product cards throughout the site.

**Features:**
- Product image with hover zoom
- Featured badge (if featured)
- Discount percentage badge
- Category name as link
- Product name (truncated)
- 5-star rating display (supports half stars)
- Review count
- Regular price (struck through)
- Sale price (highlighted)
- Stock status badge
- Add to Cart button (AJAX)
- Wishlist toggle heart button (AJAX)

**Data Expected:**
- `product.name`: String
- `product.slug`: String
- `product.price`: Decimal
- `product.original_price`: Decimal
- `product.is_featured`: Boolean
- `product.stock`: Integer
- `product.average_rating`: Decimal (0-5)
- `product.review_count`: Integer
- `product.productimage_set.first`: ProductImage instance
- `product.category.name`: String

**Responsive Behavior:**
- 1 column on mobile (xs)
- 2 columns on tablets (sm-md)
- 3-4 columns on desktop (lg-xl)

---

## Page Templates

### home.html (180 lines)
Homepage showcasing featured products and categories.

**Sections:**
1. **Hero Section**
   - Large heading
   - Subheading
   - Two CTA buttons (Shop Now, Learn More)
   - Background image placeholder

2. **Featured Products**
   - "Featured" section title
   - 4 featured product cards
   - Uses `_product_card.html` component

3. **Shop by Category**
   - Category grid (6 items)
   - Category name
   - Category icon (Font Awesome)
   - Clickable links to category filter

4. **Recently Added**
   - "New Arrivals" section
   - 4 recent product cards
   - View All link to products page

5. **Bestsellers**
   - Top selling products section
   - 4 bestseller product cards
   - Link to products page

6. **Features Grid**
   - Free Shipping icon and text
   - Secure Checkout icon and text
   - Easy Returns icon and text
   - 24/7 Support icon and text

7. **Newsletter Signup**
   - Email input
   - Subscribe button
   - Success message placeholder

**Data Expected:**
- `featured_products`: QuerySet of Product objects
- `categories`: QuerySet of Category objects
- `recent_products`: QuerySet of Product objects
- `bestseller_products`: QuerySet of Product objects

---

### products.html (200 lines)
Product listing page with advanced filtering and pagination.

**Layout:**
- Breadcrumb navigation
- Left sidebar (30% width) for filters
- Main content area (70% width) for products

**Sidebar Filters:**
- Search input
- Category dropdown
- Brand dropdown
- Price range inputs (min/max)
- In Stock checkbox
- Sort dropdown:
  - Newest First
  - Price: Low to High
  - Price: High to Low
  - Top Rated
  - Most Reviewed

**Main Content:**
- Product grid (responsive 2-4 columns)
- Product cards using `_product_card.html`
- Pagination controls:
  - First page button
  - Previous button
  - Page numbers (1, 2, 3, etc.)
  - Next button
  - Last page button

**Mobile Behavior:**
- Sidebar collapses to dropdown
- Products stack in single column
- Pagination simplified

**Data Expected:**
- `products`: Page object with product QuerySet
- `categories`: QuerySet for filter dropdown
- `brands`: QuerySet for brand filter dropdown
- `applied_filters`: Dict of current filters
- `page_obj`: Paginator page object

---

### product_detail.html (380 lines)
Detailed product view with image gallery, specifications, and reviews.

**Layout:**
- Two-column (desktop) / Single-column (mobile)
- Left: Image gallery (30%)
- Right: Product info (70%)

**Image Gallery Section:**
- Main image display
- Thumbnail strip below
- Hover zoom effect on main image
- Lazy loading support
- Image switcher on thumbnail click

**Product Information Section:**
- Breadcrumb navigation
- Product category and brand links
- Product name (large)
- SKU
- 5-star rating and review count
- Availability status

**Pricing Section:**
- Current price (large, primary color)
- Original price (struck through)
- Discount percentage badge
- Stock status alert:
  - Green "In Stock" badge
  - Red "Out of Stock" badge

**Selection & Actions:**
- Color dropdown (if variants exist)
- Quantity selector:
  - Minus button
  - Text input with number
  - Plus button
- Add to Cart button (AJAX)
- Add to Wishlist button (AJAX, heart icon)

**Trust Section:**
- 1-Year Warranty badge
- 30-Day Returns badge
- Free Shipping badge
- 24/7 Support badge

**Tabs:**
1. **Description Tab**
   - Full product description
   - Key features list
   - Specifications excerpt

2. **Specifications Tab**
   - Table with spec name and value pairs
   - Nested specifications (if applicable)

3. **Reviews Tab**
   - Review submission form (authenticated users only)
     - Star rating selector (1-5 interactive)
     - Review title input
     - Review content textarea
     - Submit button
   - Aggregate ratings breakdown
     - 5-star count and percentage
     - 4-star count and percentage
     - 3-star count and percentage
     - 2-star count and percentage
     - 1-star count and percentage
   - Reviews list
     - Review author name
     - Review date
     - Star rating
     - Verified Purchase badge
     - Review title
     - Review text
     - Helpful/Unhelpful counters

**Related Products:**
- "Related Products" section title
- 4 related product cards from same category
- Horizontal scroll on mobile

**Data Expected:**
- `product`: Product instance
- `product.productimage_set.all`: ProductImage QuerySet
- `product.productspecification_set.all`: Specification QuerySet
- `reviews`: Approved ProductReview QuerySet
- `product.average_rating`: Decimal
- `product.review_count`: Integer
- `related_products`: QuerySet of Product objects
- `product.colors`: ManyToMany related objects (if applicable)

---

### cart.html (220 lines)
Shopping cart displaying items, totals, and checkout options.

**Layout:**
- Left: Cart items (70%)
- Right: Order summary (30%, sticky)

**Cart Items Section:**
- Table with columns:
  - Product image thumbnail
  - Product details (name, SKU, color)
  - Unit price
  - Quantity controls (-, number input, +)
  - Item subtotal
  - Remove button

**Item Interaction:**
- Quantity +/- buttons trigger AJAX update
- Quantity input allows direct number entry
- Remove button with confirmation dialog
- Item removal with fade animation

**Order Summary (Sticky Sidebar):**
- Subtotal
- Shipping cost
- Tax (10%)
- Discount (if coupon applied)
- Total amount (prominent, primary color)

**Coupon Section:**
- Coupon code input
- Apply button
- Success message with savings amount
- Coupon code display (if applied)
- Remove coupon option

**Action Buttons:**
- Proceed to Checkout button (disabled if not logged in)
- Continue Shopping button (link to products)

**Empty Cart State:**
- Large icon (empty box)
- "Your cart is empty" message
- Link to continue shopping

**Data Expected:**
- `cart_items`: CartItem QuerySet with product relations
- `cart_total`: Decimal subtotal
- `shipping_cost`: Decimal
- `tax_amount`: Decimal
- `discount_amount`: Decimal (if coupon applied)
- `coupon`: Coupon instance (if applied)

---

### checkout.html (280 lines)
Shipping address and method selection.

**Layout:**
- Left: Checkout form (70%)
- Right: Order summary (30%, sticky)

**Shipping Address Section:**
- "Shipping Address" heading
- Saved addresses selector (if user has saved addresses)
  - Radio buttons for each saved address
  - Address preview
  - "Use this address" functionality
- OR "Enter new address" form
  - Full name input
  - Email input
  - Phone number input
  - Address line 1 input
  - Address line 2 input (optional)
  - City input
  - State/Province input
  - Postal code input
  - Country dropdown
  - Checkbox to save address

**Shipping Method Section:**
- "Shipping Method" heading
- Radio button selection
- For each method:
  - Method name (Standard, Express, Overnight)
  - Cost
  - Estimated delivery days
  - Description (optional)

**Order Summary (Sticky Sidebar):**
- Items list with thumbnails
  - Product image
  - Product name
  - Quantity
  - Line total
- Subtotal
- Shipping cost
- Tax
- Discount (if coupon)
- Total amount (prominent)

**Action Buttons:**
- Continue to Payment button (blue)
- Back button

**Mobile Behavior:**
- Form stacks vertically
- Sidebar becomes collapsible section

**Data Expected:**
- `cart_items`: CartItem QuerySet
- `shipping_methods`: ShippingMethod QuerySet
- `saved_addresses`: ShippingAddress QuerySet (for logged-in users)
- `cart_total`: Decimal

---

### payment.html (320 lines)
Payment method selection and card information entry.

**Order Summary Section:**
- Order number
- Order date and time

**Shipping Address Display (Read-only):**
- Full name
- Address line 1 and 2
- City, state, postal code
- Country
- Phone number

**Payment Method Selection:**
- Radio buttons for 5 payment methods:
  1. Credit Card
  2. Debit Card
  3. PayPal
  4. Apple Pay
  5. Google Pay

**Card Information Form (shown for credit/debit):**
- Cardholder name input
- Card number input (auto-formats with spaces)
- Expiry date input MM/YY (auto-formats)
- CVV input (numbers only, 3-4 digits)
- Save card checkbox

**Security Section:**
- SSL encrypted icon and text
- "100% Secure" badge
- Security features listed

**Order Summary (Sticky Sidebar):**
- Items list
- Pricing breakdown
- Total amount (highlighted)

**Action Buttons:**
- Complete Payment button (blue, disabled until form valid)
- Back to Checkout button (link)

**Mobile Behavior:**
- Form stacks vertically
- Card form fields responsive
- Summary becomes collapsible section

**Data Expected:**
- `order`: Order instance (created from checkout)
- `shipping_address`: ShippingAddress instance
- `order_items`: OrderItem QuerySet
- `order_total`: Decimal

---

### register.html (120 lines)
User registration form.

**Registration Form:**
- First name input (required)
- Last name input (required)
- Email input (required, email validation)
- Phone number input (required, phone validation)
- Password input (required)
  - Password requirements displayed
  - At least 8 characters
  - Uppercase and lowercase letters
  - Numbers and special symbols
- Confirm password input (required)
- Form submission button

**Validation:**
- Real-time field validation
- Error messages displayed below fields
- Password strength indicator
- Confirm password match validation

**Account Creation Benefits:**
- Fast Shipping icon and text
- Secure Checkout icon and text
- Easy Returns icon and text

**Navigation:**
- "Already have an account?" link to login page
- Link above signup form to login

**Data Expected:**
- None (form submits to backend)

---

### login.html (100 lines)
User login form.

**Login Form:**
- Email/Username input (required)
- Password input (required)
- Remember me checkbox
- Forgot password link

**Form Features:**
- Non-field error display (invalid credentials)
- Submit button
- Login button styling

**Navigation:**
- "Don't have an account?" link to register
- Forgot password link for password recovery

**Data Expected:**
- None (form submits to backend)

---

### order_confirmation.html (240 lines)
Order success page after purchase.

**Success Section:**
- Large checkmark icon
- "Thank You!" heading
- "Your order has been confirmed" message

**Order Details:**
- Order number (prominently displayed)
- Order date and time
- Order status badge
- Total amount (primary color)

**Order Items Section:**
- Table of purchased items
- Product image
- Product name and color
- Quantity
- Unit price
- Line total
- Tax, shipping, discount breakdown

**Shipping Address:**
- Full name
- Complete address
- Phone number

**Next Steps:**
- Confirmation email sent message
- Order tracking information
- Shipping timeline
- Tracking email notification

**Action Buttons:**
- View Order Details button (link to order detail page)
- Continue Shopping button (blue)
- My Account button (for authenticated users)

**Data Expected:**
- `order`: Order instance
- `order.orderitem_set.all`: OrderItem QuerySet

---

### wishlist.html (90 lines)
User wishlist page.

**Features:**
- Wishlist items grid (same as product listing)
- Uses `_product_card.html` for each item
- "Remove from Wishlist" functionality on cards

**Empty State:**
- Heart icon
- "Your Wishlist is Empty" message
- Browse Products button

**Navigation:**
- Back to shopping button
- Total wishlist items count

**Data Expected:**
- `wishlist_items`: WishlistItem QuerySet with product relations

---

### account/dashboard.html (280 lines)
User account dashboard and profile overview.

**Layout:**
- Left sidebar (25%): Navigation menu
- Right content (75%): Dashboard content

**Sidebar Navigation:**
- User avatar (initials in circle)
- User name and email
- Dashboard link
- Orders link
- Addresses link
- Wishlist link
- Settings link
- Logout button

**Main Content Sections:**

1. **Account Information Card**
   - Full name
   - Email address
   - Phone number
   - Member since date
   - Edit Profile button

2. **Activity Statistics Card**
   - Total Orders count
   - Total Spent amount
   - Total Reviews written count
   - Wishlist Items count

3. **Recent Orders Table**
   - Order number
   - Order date
   - Total amount
   - Status badge
   - View button (link to order detail)
   - View All Orders link

**Data Expected:**
- `user`: CustomUser instance
- `total_orders`: Integer
- `total_spent`: Decimal
- `total_reviews`: Integer
- `wishlist_count`: Integer
- `recent_orders`: QuerySet of recent Order objects

---

### account/orders.html (240 lines)
User order history and list.

**Layout:**
- Left sidebar (25%): Navigation menu (same as dashboard)
- Right content (75%): Orders list

**Order Cards:**
For each order:
- Order number (link to detail)
- Order date
- Total amount (primary color)
- Status badge (color-coded)
- View Details button

**Order Card Breakdown:**
- Order number
- Order date
- Total amount
- Status (with color badge)
- Items preview (first 3 items)
- "View Details" action button

**Empty State:**
- Large box icon
- "You haven't placed any orders yet" message
- Link to start shopping

**Status Colors:**
- Pending: Yellow
- Processing: Blue
- Shipped: Primary blue
- Delivered: Green
- Cancelled: Gray

**Data Expected:**
- `orders`: QuerySet of Order objects for current user

---

### account/order_detail.html (380 lines)
Detailed order view with timeline and information.

**Layout:**
- Left sidebar (25%): Navigation menu
- Right content (75%): Order details

**Order Header:**
- Order number
- Order date/time
- Status badge (color-coded)
- Print Invoice button
- Email Invoice button
- Total amount (primary color)

**Order Timeline:**
- Visual timeline showing order status progression
  - Order Placed ✓ (completed)
  - Processing (in progress or completed)
  - Shipped (in progress or completed)
  - Delivered (in progress or completed)
- Each step shows:
  - Icon (checkmark if completed, hourglass if pending)
  - Status name
  - Description
  - Additional info (tracking number if shipped)

**Order Items Table:**
- Product image
- Product details (name, color)
- SKU
- Unit price
- Quantity
- Subtotal

**Order Summary Card:**
- Subtotal
- Shipping cost
- Tax amount
- Discount amount (if applied)
- Total (prominent, primary color)

**Shipping Address Card:**
- Full name
- Address line 1 and 2
- City, state, postal code
- Country
- Phone number

**Action Buttons:**
- Back to Orders button

**Data Expected:**
- `order`: Order instance with items and relations
- `order.shipping_address`: ShippingAddress instance
- `order.orderitem_set.all`: OrderItem QuerySet

---

## Static Files

### CSS

#### style.css (920 lines)
Comprehensive neumorphic design system and component styling.

**Features:**

1. **CSS Variables**
   - Primary color: #007bff (blue)
   - Secondary color: #6c757d (gray)
   - Success color: #28a745 (green)
   - Danger color: #dc3545 (red)
   - Warning color: #ffc107 (yellow)
   - Info color: #17a2b8 (cyan)
   - Light background: #f8f9fa
   - Dark text: #2c3e50
   - Shadow variables (sm, md, lg)

2. **Neumorphic Components**
   - `.neomorph`: Main container with soft shadows
   - `.neomorph-light`: Lighter variant with inset shadows
   - `.neomorph-inset`: Full inset shadow effect
   - `.neomorph-btn`: Button with depth and hover effects

3. **Form Styling**
   - Input fields with custom styling
   - Focus states with glow effect
   - Error states with red border
   - Bootstrap overrides for neumorphic look
   - Select dropdowns
   - Checkboxes and radio buttons
   - Textareas

4. **Button Styles**
   - Primary button (blue)
   - Secondary button (gray)
   - Outline buttons
   - Size variants (sm, lg)
   - Hover effects with lift animation
   - Disabled states

5. **Product Cards**
   - Neumorphic background
   - Image container with rounded corners
   - Badge positioning
   - Hover zoom effect
   - Rating star display
   - Price and discount styling

6. **Navigation**
   - Sticky navbar with shadow
   - Logo and brand styling
   - Navigation links with hover effects
   - Dropdown menu styling
   - Mobile toggle button

7. **Pagination**
   - Neumorphic page links
   - Active state highlighting
   - Hover effects with lift animation
   - Disabled state for current page

8. **Alerts**
   - Success alert (green)
   - Danger alert (red)
   - Warning alert (yellow)
   - Info alert (blue)
   - Dismissible alerts with X button

9. **Tables**
   - Responsive table styling
   - Border variations
   - Hover row effects
   - Striped rows
   - Mobile-friendly wrapper

10. **Utility Classes**
    - Text color utilities
    - Background color utilities
    - Shadow utilities (sm, md, lg)
    - Rounded corner utilities
    - Spacing utilities

11. **Animations**
    - fadeIn: Smooth entrance animation
    - pulse: Cart badge update animation
    - fadeOut: Item removal animation

12. **Responsive Design**
    - Mobile breakpoint: 768px
    - Tablet breakpoint: 992px
    - Responsive grid adjustments
    - Mobile navigation toggle
    - Stack layouts on small screens

---

## JavaScript Modules

### cart.js (220 lines)
Shopping cart AJAX operations and UI updates.

**Functions:**

1. **addToCart(productId, quantity, selectedColor)**
   - AJAX POST to `/cart/add/{productId}/`
   - Sends quantity and color in JSON body
   - Updates cart badge count with pulse animation
   - Shows success notification
   - Highlights cart button briefly
   - Error handling with user-friendly messages
   - Disables button during request

2. **updateCart(itemId, quantity)**
   - AJAX POST to `/cart/update/{itemId}/`
   - Sends new quantity
   - Updates cart totals display:
     - Subtotal
     - Tax (10%)
     - Total
     - Discount (if applied)
   - Item subtotal update
   - Shows loading state

3. **removeFromCart(itemId)**
   - Asks confirmation before removing
   - AJAX POST to `/cart/remove/{itemId}/`
   - Removes item from DOM with fade animation
   - Updates cart badge count
   - Updates totals
   - Reloads page if cart becomes empty
   - Shows success notification

4. **applyCoupon(couponCode)**
   - AJAX POST to `/cart/coupon/`
   - Validates coupon on server
   - Updates discount display
   - Shows savings amount in notification
   - Prevents duplicate coupon application
   - Error handling for invalid coupons

5. **updateCartBadge(count)**
   - Updates badge number
   - Triggers pulse animation
   - Handles empty cart (hides or removes badge)

6. **updateCartTotals(response)**
   - Updates display elements from AJAX response:
     - Subtotal element
     - Tax element
     - Discount element
     - Total element
   - Conditionally displays discount row
   - Updates all relevant DOM elements

7. **showNotification(message, type)**
   - Creates dismissible alert with icon
   - Auto-dismisses after 5 seconds
   - Positioned fixed top right
   - Type variants: success, error, warning, info
   - Icon based on type

**Event Listeners:**
- Add to Cart button clicks
- Quantity +/- button clicks
- Remove button clicks
- Coupon form submission

**Global Variables:**
- Cart count badge selector
- Cart totals selectors
- CSRF token for AJAX

---

### wishlist.js (70 lines)
Wishlist AJAX operations and UI updates.

**Functions:**

1. **toggleWishlist(productId)**
   - AJAX POST to `/wishlist/add/` or `/wishlist/remove/`
   - Toggles button state based on response
   - Updates heart icon:
     - Filled heart when in wishlist
     - Empty heart when not in wishlist
   - Updates button text if present:
     - "Add to Wishlist" / "Remove from Wishlist"
   - Shows notifications:
     - "Added to wishlist!"
     - "Removed from wishlist!"
   - Authentication check:
     - If not authenticated, shows message
     - Redirects to login page
   - Disables button during request

**Event Listeners:**
- Wishlist heart button clicks (across all pages)

**Global Variables:**
- CSRF token for AJAX
- Success notification function reference

---

### gallery.js (55 lines)
Product image gallery with thumbnail selection and lazy loading.

**ImageGallery Class:**

1. **Constructor(containerElement)**
   - Takes DOM container with gallery elements
   - Stores references to main image and thumbnails

2. **init()**
   - Sets up event listeners for thumbnails
   - Initializes lazy loading
   - Calls on DOM ready

3. **selectImage(thumbnail)**
   - Gets image source from thumbnail
   - Fades out main image
   - Updates main image source
   - Fades back in with transition
   - Updates thumbnail highlight
   - Removes active class from previous thumbnail
   - Adds active class to new thumbnail

**Lazy Loading:**
- Uses IntersectionObserver API
- Detects images with `data-src` attribute
- Loads image when visible in viewport
- Moves source from `data-src` to `src`
- Improves initial page load performance

**Initialization:**
- Auto-initializes on DOM load
- Works with any gallery structure

---

### main.js (300 lines)
Utility functions, form validation, and accessibility features.

**FormValidator Class:**

1. **Constructor(formElement)**
   - Takes form DOM element
   - Sets up validation rules
   - Initializes error tracking

2. **validateField(field)**
   - Validates based on field type
   - Field types supported:
     - email: Regex pattern validation
     - tel: Phone number format and length
     - password: Minimum 8 characters, complexity
     - required: Non-empty check
   - Shows/hides error messages
   - Adds/removes is-invalid class

3. **validateForm()**
   - Validates all fields
   - Prevents submission if invalid
   - Returns true/false for validity

**Utility Functions:**

1. **formatCurrency(amount)**
   - Formats number as USD currency
   - Returns: "$X.XX" format
   - Handles decimals and rounding

2. **debounce(func, delay)**
   - Debounces function execution
   - Returns: debounced function
   - Useful for search, resize events
   - Delay in milliseconds

3. **copyToClipboard(text)**
   - Copies text to clipboard
   - Shows notification on success
   - Handles browser compatibility

4. **updatePageTitle(newTitle)**
   - Updates document title dynamically
   - Updates browser tab title

5. **showNotification(message, type)**
   - Creates and displays dismissible alert
   - Auto-dismisses after 5 seconds
   - Shared with cart.js
   - Positioned fixed top right

**Accessibility Features:**

1. **Keyboard Shortcuts**
   - Ctrl/Cmd + K: Focus search input
   - Escape: Close open modals
   - Smooth scroll for anchor links

2. **Screen Reader Support**
   - Proper ARIA labels on interactive elements
   - Skip link to main content
   - Semantic HTML structure

3. **Mobile Responsive**
   - Responsive table wrapper for small screens
   - Adjusts form field sizing
   - Touch-friendly button sizing

**Dynamic Content Handling:**

1. **reinitializeComponents()**
   - Re-attaches event listeners to AJAX-loaded content
   - Updates FormValidator on new forms
   - Reinitializes gallery on new images
   - Prevents duplicate handlers

2. **Event Delegation**
   - Uses delegated event listeners
   - Works with dynamically added DOM elements
   - Tracks initialized state on elements

**Debug Logging:**

1. **Conditional Logging**
   - Checks `window.DEBUG` flag
   - Logs available functions if enabled
   - Helps with development/troubleshooting

2. **Console Output**
   - Lists all available utility functions
   - Logs AJAX requests (if DEBUG=true)
   - Helps identify JavaScript errors

**DOM Initialization:**
- Automatically runs on document ready
- Initializes FormValidator on all forms
- Initializes gallery if element present
- Sets up event delegated listeners

---

## Form Integration

### Registration Form
- Backend: `ekartapp.forms.UserRegistrationForm`
- Template: `register.html`
- Fields: first_name, last_name, email, phone_number, password, confirm_password
- Validation:
  - Client-side: FormValidator class
  - Server-side: Django form validation
  - Email uniqueness check
  - Password strength validation

### Login Form
- Backend: Django's AuthenticationForm
- Template: `login.html`
- Fields: username/email, password, remember_me
- Validation:
  - Invalid credentials error display
  - Non-field error messages

### Product Filter Form
- Template: `products.html` sidebar
- Fields: search, category, brand, price_min, price_max, in_stock, sort
- AJAX submission (if implemented)
- URL parameter encoding

### Checkout Form
- Backend: `ekartapp.forms.CheckoutForm`
- Template: `checkout.html`
- Fields: full_name, email, phone, address_line1, address_line2, city, state, postal_code, country, shipping_method
- Validation:
  - Client-side: FormValidator class
  - Server-side: Form validation
  - Address validation

### Payment Form
- Template: `payment.html`
- Fields: cardholder_name, card_number, expiry_date, cvv, save_card
- Validation:
  - Card number format (Luhn algorithm)
  - Expiry date format
  - CVV length and format
  - Real-time formatting (auto-spacing)

### Review Form
- Template: `product_detail.html` (in reviews tab)
- Fields: rating, title, content
- Validation:
  - Rating required (1-5)
  - Title required
  - Content required
  - Author automatically set to logged-in user

---

## Component Interaction Flow

### Shopping Workflow
1. User browses products on `home.html` or `products.html`
2. Clicks "Add to Cart" button
3. `cart.js` sends AJAX request to `/cart/add/`
4. Backend returns cart count
5. Badge updates with pulse animation
6. User navigates to `cart.html`
7. Cart items display with quantity controls
8. User adjusts quantities or applies coupon
9. User clicks "Proceed to Checkout"
10. Redirects to `checkout.html` (if authenticated)
11. User selects/enters shipping address
12. User selects shipping method
13. User clicks "Continue to Payment"
14. Redirects to `payment.html`
15. User selects payment method
16. User enters card details (if applicable)
17. User clicks "Complete Payment"
18. Backend processes payment
19. Redirects to `order_confirmation.html`
20. Order details displayed

### Wishlist Workflow
1. User clicks heart icon on product card
2. `wishlist.js` sends AJAX request
3. Backend adds/removes product from wishlist
4. Heart icon toggles (filled/unfilled)
5. Success notification displayed
6. User can view wishlist via header link
7. `wishlist.html` displays all wishlist items

### Product Discovery Workflow
1. User visits `home.html`
2. Browses featured products and categories
3. Clicks category link
4. Redirects to `products.html` with category filter applied
5. User adjusts filters (price, brand, etc.)
6. Product grid updates (AJAX or page reload)
7. User clicks product card
8. Redirects to `product_detail.html`
9. Views images, specs, and reviews
10. Can add to cart or wishlist
11. Can submit review (if authenticated)

---

## Conclusion

This comprehensive frontend implementation provides a complete user-facing e-commerce platform with:
- Modern responsive design using Bootstrap 5
- Unique neumorphic styling throughout
- Smooth AJAX interactions without page reloads
- Real-time form validation
- Accessibility features for all users
- Mobile-first responsive layouts
- Professional visual hierarchy and design

All components are designed to work seamlessly with the Django backend, following best practices for web development and user experience.
