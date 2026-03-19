# Nitec Audio Store - E-Commerce Backend Architecture

Complete backend implementation for the Nitec Audio Store e-commerce platform built with Django.

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Database Schema](#database-schema)
4. [Request-Response Lifecycle](#request-response-lifecycle)
5. [API Endpoints](#api-endpoints)
6. [Authentication & Authorization](#authentication--authorization)
7. [Business Logic Layer](#business-logic-layer)
8. [Email System](#email-system)
9. [Error Handling](#error-handling)
10. [Performance Optimization](#performance-optimization)
11. [Security Considerations](#security-considerations)
12. [Deployment Checklist](#deployment-checklist)

---

## Overview

The Nitec Audio Store backend is a production-ready Django application implementing a complete e-commerce workflow including:

- **User Management**: Custom user model with email-based authentication, profile management, email/phone verification
- **Product Catalog**: Categories, brands, products with images, specifications, reviews, ratings, and inventory
- **Shopping Cart**: Session-based and user-based carts with cart merging on login
- **Order Processing**: Complete order lifecycle (pending → confirmed → processing → shipped → delivered)
- **Payment Integration**: Abstract payment service supporting multiple gateways (Stripe, PayPal, etc.)
- **Promotional System**: Coupons with percentage/fixed discounts, usage limits, and validation
- **Review System**: User reviews with approval workflow, rating aggregation, and helpful/unhelpful tracking
- **Wishlist**: User wishlist with easy add/remove functionality
- **Email Notifications**: Transactional emails for order confirmations, status updates, reviews
- **Admin Interface**: Comprehensive Django admin with filters, actions, and bulk operations

### Technology Stack

- **Framework**: Django 5.2.5
- **Database**: SQLite (development), PostgreSQL (production)
- **Authentication**: Django's built-in auth system + Custom User model
- **Forms**: Django Forms with Bootstrap styling
- **ORM**: Django ORM with select_related, prefetch_related optimization
- **Email**: Django's mail system with HTML templates
- **Admin**: Django admin with customizations

---

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     FRONTEND (Templates)                     │
│          HTML Templates with Bootstrap Styling              │
└────────────────┬────────────────────────────────────────────┘
                 │ HTTP Requests (GET/POST)
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                    URLS & ROUTING (urls.py)                  │
│        Semantic URL patterns with app namespacing           │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                   VIEWS LAYER (views.py)                     │
│    Function-based views handling requests and rendering     │
│              context, AJAX endpoints                        │
└────────────────┬────────────────────────────────────────────┘
                 │
    ┌────────────┴──────────────┬──────────────┐
    ▼                           ▼              ▼
┌─────────────┐          ┌──────────────┐  ┌────────────┐
│Forms (forms │          │  Services    │  │ Decorators │
│.py)        │          │ (services.py)│  │(decorators)│
└─────────────┘          └──────────────┘  └────────────┘
    │                           │
    │                    ┌──────┴────────┐
    │                    ▼               ▼
    │          ┌─────────────────┐  ┌──────────────┐
    │          │ Cart Service    │  │Order Service │
    │          │ Coupon Service  │  │Payment Svc   │
    │          │Inventory Service│  │Email Service │
    │          └─────────────────┘  └──────────────┘
    │                    │
    └────────────┬───────┘
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                   MODELS LAYER (models.py)                   │
│        21 Django models with relationships and logic         │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────────┐
│                   DATABASE (SQLite/PostgreSQL)               │
│           Normalized relational schema with indexes          │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                  SIGNALS (signals.py)                        │
│  Post-save handlers for rating updates, email notifications,│
│           inventory management, profile creation            │
└─────────────────────────────────────────────────────────────┘
```

### Code Organization

```
ekartapp/
├── models.py              # 21 Django models (1100+ lines)
├── views.py               # 30+ view functions (850+ lines)
├── forms.py               # 13+ form classes (600+ lines)
├── services.py            # 7 service classes (700+ lines)
├── urls.py                # 30+ URL patterns (100+ lines)
├── admin.py               # 20+ admin classes (900+ lines)
├── signals.py             # Signal handlers for automation (400+ lines)
├── decorators.py          # Custom decorators (500+ lines)
├── migrations/            # Database migrations
├── templates/             # HTML templates
│   ├── base.html
│   ├── home.html
│   ├── products.html
│   ├── product_detail.html
│   ├── cart.html
│   ├── checkout.html
│   ├── payment.html
│   ├── order_confirmation.html
│   └── account/
├── static/                # CSS, JavaScript, images
└── __init__.py
```

---

## Database Schema

### Entity-Relationship Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     USER MANAGEMENT                          │
├─────────────────────────────────────────────────────────────┤
│ CustomUser (extends AbstractUser)                           │
│   ├─ id (UUID, PK)                                          │
│   ├─ email (unique) ◄──────────────────┐                   │
│   ├─ first_name, last_name             │                   │
│   ├─ phone_number                      │                   │
│   ├─ is_verified_email                 │                   │
│   ├─ is_verified_phone                 │                   │
│   └─ profile_image (FK)                │                   │
│                                        │                   │
│ UserProfile (1:1 with CustomUser)      │                   │
│   ├─ user (OneToOne) ◄─────────────────┼───────────────────┤
│   ├─ bio                               │   ├─ Newsletter │
│   ├─ gender                            │   ├─ Language  │
│   ├─ newsletter_subscribed             │   └─ Timezone  │
│   └─ language/timezone                 │                   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                  PRODUCT CATALOG                             │
├─────────────────────────────────────────────────────────────┤
│ Category                                                    │
│   ├─ id (UUID, PK)                                          │
│   ├─ name, slug                                             │
│   ├─ description                                            │
│   └─ display_order, is_active                               │
│        ▲                                                    │
│        │ (1:Many)                                           │
│        │                                                    │
│ Brand ◄────────┬──────► Product                             │
│   ├─ id        │        ├─ id (UUID, PK)                    │
│   ├─ name      │        ├─ sku (unique)                     │
│   ├─ slug      │        ├─ name, slug                       │
│   └─ is_active │        ├─ category (FK) ──────►            │
│                │        ├─ brand (FK) ─────────►            │
│                │        ├─ description, short_desc          │
│                │        ├─ price, original_price            │
│                │        ├─ discount_percentage              │
│                │        ├─ stock_quantity, is_in_stock      │
│                │        ├─ average_rating (auto-calculated) │
│                │        ├─ total_reviews                    │
│                │        ├─ colors (JSON)                    │
│                │        ├─ is_featured, is_bestseller       │
│                │        ├─ is_active                        │
│                │        ├─ seo_title, seo_description       │
│                │        └─ seo_keywords                     │
│                │            ▲                               │
│                │            │ (1:Many)                      │
│                │            │                               │
│                │        ProductImage                        │
│                │        ├─ product (FK)                     │
│                │        ├─ image (ImageField)               │
│                │        ├─ alt_text                         │
│                │        ├─ is_primary                       │
│                │        └─ display_order                    │
│                │                                            │
│                │        ProductSpecification                │
│                │        ├─ product (FK)                     │
│                │        ├─ key, value                       │
│                │        └─ display_order                    │
│                │                                            │
│                └────► Review                                │
│                      ├─ product (FK)                        │
│                      ├─ user (FK)                           │
│                      ├─ rating (1-5)                        │
│                      ├─ title, content                      │
│                      ├─ is_approved                         │
│                      ├─ is_verified_purchase                │
│                      ├─ helpful_count, unhelpful_count      │
│                      └─ created_at, updated_at              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                  SHOPPING & CART                             │
├─────────────────────────────────────────────────────────────┤
│ Wishlist (User's saved items)                               │
│   ├─ user (FK) ◄──────────────┐                             │
│   ├─ products (M:M via            ├─ WishlistItem          │
│   │    WishlistItem)              ├─ wishlist (FK)         │
│   └─ created_at                   ├─ product (FK)          │
│                                   └─ added_at              │
│                                                             │
│ Cart (Session-based or User-based)                          │
│   ├─ user (FK, nullable) ◄───────┐                         │
│   ├─ session_key (nullable)       │                         │
│   ├─ subtotal (cached)            │                         │
│   ├─ discount_amount              │                         │
│   ├─ created_at, updated_at       │                         │
│   └─ items (1:Many)               │                         │
│        │                          │                         │
│        └─► CartItem               │                         │
│            ├─ cart (FK) ◄─────────┘                         │
│            ├─ product (FK)                                  │
│            ├─ quantity                                      │
│            ├─ selected_color                                │
│            ├─ price_at_add                                  │
│            └─ created_at                                    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                  ORDER & PAYMENT                             │
├─────────────────────────────────────────────────────────────┤
│ Order (Complete order lifecycle)                            │
│   ├─ order_number (unique)                                  │
│   ├─ user (FK, nullable) ◄─────────┐                        │
│   ├─ guest_email (for guests)      │                        │
│   ├─ status (pending|confirmed|...) │                        │
│   ├─ shipping_address (FK) ─────────┼───► ShippingAddress   │
│   ├─ shipping_method (FK) ──────────┼───► ShippingMethod    │
│   ├─ coupon_code (FK) ─────────────┤                        │
│   ├─ tracking_number               │                        │
│   ├─ estimated_delivery            │                        │
│   ├─ subtotal, shipping_cost       │                        │
│   ├─ tax_amount, discount_amount   │                        │
│   ├─ total_amount                  │                        │
│   ├─ notes, customer_notes         │                        │
│   ├─ created_at, confirmed_at      │                        │
│   ├─ shipped_at, delivered_at      │                        │
│   └─ items (1:Many)                │                        │
│        │                           │                        │
│        └─► OrderItem               │                        │
│            ├─ order (FK)           │                        │
│            ├─ product (FK)         │                        │
│            ├─ quantity             │                        │
│            ├─ price                │                        │
│            └─ selected_color       │                        │
│                                    │                        │
│        ─────────────────────────────┘                        │
│        OrderStatusHistory                                    │
│        ├─ order (FK)                                         │
│        ├─ status                                             │
│        ├─ notes                                              │
│        ├─ created_by (FK)                                    │
│        └─ created_at                                         │
│                                                              │
│ ShippingAddress                                              │
│   ├─ user (FK)                                               │
│   ├─ full_name, email, phone                                │
│   ├─ address_line1, address_line2                           │
│   ├─ city, state, postal_code, country                      │
│   ├─ is_default                                             │
│   └─ created_at, updated_at                                 │
│                                                              │
│ ShippingMethod                                               │
│   ├─ name, description                                       │
│   ├─ cost                                                    │
│   ├─ estimated_days                                         │
│   ├─ is_active                                              │
│   └─ display_order                                          │
│                                                              │
│ Payment (Payment processing)                                 │
│   ├─ transaction_id (unique)                                │
│   ├─ order (FK)                                             │
│   ├─ amount, currency                                       │
│   ├─ payment_method                                         │
│   ├─ status (pending|processing|completed|failed|refunded)  │
│   ├─ card_last_four, card_brand                             │
│   ├─ created_at, processed_at                               │
│   └─ updated_at                                             │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                 PROMOTIONS & CONTACT                         │
├─────────────────────────────────────────────────────────────┤
│ Coupon (Discount codes)                                     │
│   ├─ code (unique)                                          │
│   ├─ description                                            │
│   ├─ discount_type (percentage|fixed)                       │
│   ├─ discount_value                                         │
│   ├─ min_purchase_amount                                    │
│   ├─ max_discount_amount                                    │
│   ├─ usage_limit (global)                                   │
│   ├─ usage_per_user                                         │
│   ├─ valid_from, valid_to (datetime)                        │
│   ├─ is_active, is_public                                   │
│   └─ created_at, updated_at                                 │
│                                                              │
│ ContactMessage (Customer messages)                          │
│   ├─ name, email, subject                                   │
│   ├─ message, response                                      │
│   ├─ user (FK, nullable)                                    │
│   ├─ is_read, is_resolved                                   │
│   └─ created_at                                             │
│                                                              │
│ FAQ (Frequently Asked Questions)                            │
│   ├─ question, answer                                       │
│   ├─ category                                               │
│   ├─ is_active                                              │
│   ├─ display_order                                          │
│   └─ created_at, updated_at                                 │
└─────────────────────────────────────────────────────────────┘
```

### Key Constraints

- **Primary Keys**: UUID for all models except CustomUser (uses Django's default)
- **Unique Constraints**: 
  - CustomUser.email
  - Product.sku
  - Order.order_number
  - Coupon.code
  - Payment.transaction_id
  - CartItem: unique_together on (cart, product, selected_color)
- **Foreign Keys**: 
  - CASCADE for product catalog relationships
  - SET_NULL for audit/history trails
  - PROTECT for critical references
- **Indexes**: Created on frequently searched fields (email, sku, order_number, status)

---

## Request-Response Lifecycle

### 1. User Registration Flow

```
┌─────────────────┐
│ User visits     │
│ /register page  │
└────────┬────────┘
         │
         ▼
    GET /accounts/register/
         │
         ├─► View: register_view()
         │   ├─► Render: registration form (CustomUserCreationForm)
         │   └─► Template: register.html
         │
         └─► User fills form & submits
             │
             ▼
         POST /accounts/register/
             │
             ├─► Form validation
             │   ├─ Email uniqueness check
             │   ├─ Password strength validation
             │   └─ Password matching
             │
             ├─► Form valid:
             │   ├─► CustomUser model created (signals trigger UserProfile creation)
             │   ├─► UserProfile created automatically (post_save signal)
             │   ├─► User auto-logged in (login())
             │   ├─► Success message displayed
             │   └─► Redirect to home page
             │
             └─► Form invalid:
                 ├─ Re-render form with errors
                 └─ Display validation error messages
```

**Signal Flow**:
1. `CustomUser.post_save` → Creates `UserProfile`
2. `CustomUser.post_save` → Saves `UserProfile` if exists

### 2. Product Browsing & Search Flow

```
┌─────────────────┐
│ User visits     │
│ /products page  │
└────────┬────────┘
         │
         ▼
    GET /products/
         │
         ├─► View: product_list_view()
         │   ├─► Get GET parameters: q, category, brand, price_min, price_max
         │   │
         │   ├─► ProductService.search_products()
         │   │   ├─ Search in name, description, SKU using Q objects
         │   │   └─ Returns matching products
         │   │
         │   ├─► ProductService.filter_products()
         │   │   ├─ Filter by category (exact match)
         │   │   ├─ Filter by brand (exact match)
         │   │   ├─ Filter by price range (gte, lte)
         │   │   ├─ Filter by rating (gte)
         │   │   ├─ Filter by stock (is_in_stock)
         │   │   ├─ Apply sorting (newest, price, rating, bestseller)
         │   │   └─ Returns filtered queryset
         │   │
         │   ├─► Pagination
         │   │   ├─ Paginator(products, 12) - 12 per page
         │   │   ├─ Get current page from request.GET['page']
         │   │   └─ Handle pagination errors
         │   │
         │   ├─► Build context
         │   │   ├─ products: paginated queryset
         │   │   ├─ categories: all active categories
         │   │   ├─ brands: filtered brands (based on available products)
         │   │   ├─ applied_filters: dict of active filters
         │   │   └─ paginator: pagination info
         │   │
         │   └─► Render: products.html with context
         │
         └─► Optimization
             ├─ select_related('category', 'brand')
             ├─ prefetch_related('productimage_set')
             └─ only('id', 'name', 'price', ...) - limited fields
```

**Search Example**: GET `/products/?q=speaker&category=1&price_min=50&price_max=500`

### 3. Product Detail & Review Flow

```
┌────────────────────┐
│ User clicks on     │
│ product in listing │
└────────┬───────────┘
         │
         ▼
    GET /product/<slug>/
         │
         ├─► View: product_detail_view()
         │   ├─► Get product by slug
         │   │
         │   ├─► Build context:
         │   │   ├─ product: with select_related('category', 'brand')
         │   │   ├─ images: related ProductImage objects
         │   │   ├─ specifications: related ProductSpecification objects
         │   │   ├─ approved_reviews: Review objects with is_approved=True
         │   │   ├─ rating_breakdown: aggregate by rating (1-5 stars)
         │   │   ├─ user_review: user's existing review (if logged in)
         │   │   ├─ related_products: same category (limit 4)
         │   │   └─ review_form: ReviewForm instance
         │   │
         │   └─► Render: product_detail.html
         │
         └─► User submits review (if logged in)
             │
             ▼
         POST /product/<slug>/ (with review data)
             │
             ├─► require_login check
             │
             ├─► ReviewForm validation
             │   ├─ Check minimum title length (3 chars)
             │   ├─ Check minimum content length (10 chars)
             │   └─ Check maximum content length (5000 chars)
             │
             ├─► Form valid:
             │   ├─► Create Review object
             │   │   ├─ is_approved=False (requires admin approval)
             │   │   └─ is_verified_purchase=True if user bought product
             │   │
             │   ├─► Trigger signal: post_save(Review)
             │   │   ├─ Signal: update_product_rating_on_review_save()
             │   │   │   ├─ Get all approved reviews for product
             │   │   │   ├─ Calculate average rating (rounded to 1 decimal)
             │   │   │   ├─ Count total approved reviews
             │   │   │   └─ Update product.average_rating, product.total_reviews
             │   │   │
             │   │   └─ Recalculate whenever review is approved
             │   │
             │   ├─► Success message: "Review submitted for approval"
             │   └─► Redirect to product detail
             │
             └─► Form invalid: Display errors
```

**Signal Flow**:
1. Review created with `is_approved=False`
2. Admin approves review in Django admin
3. post_save signal fires automatically
4. Product.average_rating and Product.total_reviews updated

### 4. Shopping Cart Flow

```
┌──────────────────┐      ┌──────────────────┐
│ Anonymous User   │      │ Authenticated    │
│ Cart in Session  │      │ User Cart in DB  │
└────────┬─────────┘      └────────┬─────────┘
         │                         │
         └────────────┬────────────┘
                      │
                      ▼
         POST /cart/add/<product_id>/
                      │
         ├─► View: add_to_cart_view() (@require_ajax)
         │   │
         │   ├─► Parse JSON: {quantity, selected_color}
         │   │
         │   ├─► CartService.add_to_cart()
         │   │   ├─ Get or create cart (session or user-based)
         │   │   ├─ Get product by ID
         │   │   ├─ Stock validation
         │   │   │   └─ If stock < quantity: return error JSON
         │   │   ├─ Get or create CartItem
         │   │   │   ├─ Unique key: (cart, product, selected_color)
         │   │   │   └─ If exists: update quantity
         │   │   ├─ Trigger post_save(CartItem) signal
         │   │   └─ Return success with updated cart count
         │   │
         │   └─► Return JSON: {success: true, cart_count: 3, message: '...'}
         │
         └─► JavaScript updates UI (cart count badge)

         ┌──────────────────────────────────────┐
         │ GET /cart/ - View Cart               │
         └──────────────┬───────────────────────┘
                        │
         ├─► View: cart_view()
         │   ├─ Get cart (session or user)
         │   ├─ Build context:
         │   │   ├─ cart_items: CartItem.objects.select_related('product')
         │   │   ├─ subtotal: cart.get_subtotal()
         │   │   ├─ tax: cart.get_tax()
         │   │   ├─ discount: cart.get_discount()
         │   │   ├─ total: cart.get_total()
         │   │   └─ coupon_form: CouponForm
         │   │
         │   └─► Render: cart.html
         │
         └─► User updates quantity or removes items
             │
             ▼
         POST /cart/update/<item_id>/
             │
         ├─► View: update_cart_item_view() (@require_ajax)
         │   ├─ Get CartItem
         │   ├─ Validate new quantity (> 0, <= stock)
         │   ├─ Update CartItem.quantity
         │   ├─ Return JSON with new subtotal/total
         │   └─► Trigger post_save(CartItem) signal
             │
         └─► JavaScript updates cart display

         POST /cart/remove/<item_id>/
             │
         ├─► View: remove_from_cart_view() (@require_ajax)
         │   ├─ Delete CartItem
         │   ├─ Return JSON success
         │   └─► Trigger post_delete(CartItem) signal
             │
         └─► JavaScript removes item from display

         POST /cart/coupon/
             │
         ├─► View: apply_coupon_view() (@require_ajax)
         │   ├─ Parse JSON: {coupon_code}
         │   │
         │   ├─ CouponService.validate_coupon()
         │   │   ├─ Check code exists
         │   │   ├─ Check valid_from <= now <= valid_to
         │   │   ├─ Check global usage limit
         │   │   ├─ Check per-user usage limit
         │   │   └─ Check minimum purchase amount
         │   │
         │   ├─ If valid:
         │   │   ├─ CouponService.calculate_discount()
         │   │   │   ├─ If percentage: discount = subtotal * (discount_value/100)
         │   │   │   ├─ If fixed: discount = discount_value
         │   │   │   ├─ Cap at max_discount_amount if set
         │   │   │   └─ Return discount amount
         │   │   │
         │   │   ├─ cart.coupon_code = coupon
         │   │   ├─ cart.discount_amount = discount
         │   │   ├─ cart.save()
         │   │   ├─ Return JSON: {success: true, discount: 10.00, new_total: 89.99}
         │   │   │
         │   │   └─ JavaScript updates cart display
         │   │
         │   └─ If invalid: Return error JSON
```

**Cart State Management**:
- **Anonymous**: `session['cart_id'] = cart.id` + CartItem objects with `cart.session_key = request.session.session_key`
- **Authenticated**: `cart.user = request.user` + CartItem objects with `cart.user = request.user`
- **On Login**: CartService.merge_carts() moves anonymous cart items to user cart

### 5. Checkout & Order Processing Flow

```
GET /checkout/
         │
    ├─► View: checkout_view() (@require_login)
    │   ├─ Get user's cart
    │   ├─ Build context:
    │   │   ├─ cart_items: with totals
    │   │   ├─ shipping_addresses: user's saved addresses
    │   │   ├─ address_form: ShippingAddressForm
    │   │   ├─ shipping_methods: all active methods
    │   │   ├─ shipping_form: ShippingMethodForm
    │   │   ├─ subtotal, tax, total
    │   │   └─ coupon_code: if applied
    │   │
    │   └─► Render: checkout.html
    │
    └─► User selects/enters shipping address & method
        │
        ▼
    POST /checkout/
        │
    ├─► Validate address form (ShippingAddressForm)
    │   ├─ Validate address fields
    │   ├─ Validate phone number format
    │   └─ Store address (new or existing)
    │
    ├─► Validate shipping method form
    │   └─ Get ShippingMethod object
    │
    ├─► OrderService.create_order_from_cart()
    │   │   (This is wrapped in @transaction.atomic for consistency)
    │   │
    │   ├─ Validate cart items still in stock
    │   │
    │   ├─ Create Order object:
    │   │   ├─ Generate unique order_number (timestamp-based)
    │   │   ├─ Set user reference
    │   │   ├─ Set shipping_address
    │   │   ├─ Set shipping_method
    │   │   ├─ Calculate subtotal (sum of item prices)
    │   │   ├─ Calculate tax: subtotal * TAX_RATE
    │   │   ├─ Calculate discount: cart.discount_amount
    │   │   ├─ Calculate total: subtotal + shipping + tax - discount
    │   │   ├─ Set status='pending'
    │   │   └─ Save to database
    │   │
    │   ├─ Create OrderItem objects (one per CartItem):
    │   │   ├─ Reference order
    │   │   ├─ Reference product
    │   │   ├─ Copy quantity, price, selected_color
    │   │   └─ Save to database
    │   │
    │   ├─ Create OrderStatusHistory:
    │   │   ├─ status='pending'
    │   │   ├─ notes='Order created'
    │   │   ├─ created_by=request.user
    │   │   └─ Save to database
    │   │
    │   ├─ InventoryService.reduce_stock():
    │   │   ├─ For each OrderItem:
    │   │   │   ├─ product.stock_quantity -= quantity
    │   │   │   ├─ Update is_in_stock flag
    │   │   │   └─ Save product
    │   │   │
    │   │   └─ Log inventory changes
    │   │
    │   ├─ Clear user's cart:
    │   │   ├─ Delete all CartItem objects
    │   │   ├─ Delete Cart object
    │   │   └─ Delete session['cart_id']
    │   │
    │   └─ Return Order object
    │
    ├─► Trigger signal: post_save(Order)
    │   └─ Signal: send_order_notification()
    │       ├─ EmailService.send_order_confirmation(order)
    │       └─ Render email template with order details
    │           ├─ Order number
    │           ├─ Items with quantities/prices
    │           ├─ Shipping address
    │           ├─ Order total
    │           └─ Tracking link (if available)
    │
    ├─► Display success message
    └─► Redirect to /checkout/payment/<order_id>/

    GET /checkout/payment/<order_id>/
        │
    ├─► View: payment_view() (@require_login + @require_order_owner)
    │   ├─ Get order
    │   ├─ Build context:
    │   │   ├─ order: with all related objects
    │   │   ├─ order_total: order.total_amount
    │   │   └─ payment_form: PaymentMethodForm
    │   │
    │   └─► Render: payment.html (payment form)
    │
    └─► User selects payment method & enters card details
        │
        ▼
    POST /checkout/payment/<order_id>/
        │
    ├─► Validate PaymentMethodForm
    │   └─ Get payment_method choice
    │
    ├─► If credit/debit card:
    │   ├─ Validate CreditCardForm
    │   │   ├─ Card number (16 digits)
    │   │   ├─ Expiry date (valid, not expired)
    │   │   └─ CVV (3-4 digits)
    │   │
    │   └─► PaymentService.process_payment()
    │       ├─ Create Payment object:
    │       │   ├─ transaction_id: generate unique ID
    │       │   ├─ amount: order.total_amount
    │       │   ├─ payment_method: 'credit_card'
    │       │   ├─ card_last_four: last 4 digits
    │       │   ├─ card_brand: Visa/Mastercard/Amex
    │       │   └─ status='processing'
    │       │
    │       ├─ Call payment gateway (Stripe/PayPal)
    │       │   └─ In production, tokenize card with Stripe API
    │       │
    │       ├─ Update Payment.status based on gateway response:
    │       │   ├─ Success: status='completed'
    │       │   └─ Failure: status='failed'
    │       │
    │       ├─ If payment successful:
    │       │   ├─ Update Order.status='confirmed'
    │       │   ├─ Create OrderStatusHistory: status='confirmed'
    │       │   └─ Trigger post_save(Order) → send confirmation email
    │       │
    │       └─ Return success/failure response
    │
    ├─ If payment successful:
    │   ├─ Success message
    │   └─► Redirect to /order/confirmation/<order_id>/
    │
    └─ If payment failed:
        ├─ Error message
        └─► Redirect to /checkout/payment/<order_id>/ to retry
```

### 6. User Login with Cart Merging Flow

```
GET /accounts/login/
    │
    ├─► Render: login.html (login form)
    │
    └─► User enters email & password
        │
        ▼
    POST /accounts/login/
        │
    ├─► CustomAuthenticationForm validation
    │   ├─ Check email exists
    │   └─ Check password matches
    │
    ├─► Form valid:
    │   ├─► login(request, user)
    │   │
    │   ├─► CartService.merge_carts()
    │   │   ├─ Get anonymous cart from session
    │   │   │   └─ cart = Cart.objects.filter(session_key=request.session.session_key)
    │   │   │
    │   │   ├─ Get or create user cart
    │   │   │   └─ user_cart = Cart.objects.get_or_create(user=user)[0]
    │   │   │
    │   │   ├─ Move items from anonymous to user cart:
    │   │   │   ├─ For each item in anonymous_cart.cartitem_set.all():
    │   │   │   │   ├─ Check if same product+color exists in user_cart
    │   │   │   │   ├─ If exists: add quantities
    │   │   │   │   ├─ If not: move item to user_cart
    │   │   │   │   └─ Delete from anonymous_cart
    │   │   │   │
    │   │   │   └─ Update related objects:
    │   │   │       ├─ Set item.cart = user_cart
    │   │   │       └─ Clear session_key from cartitems
    │   │   │
    │   │   └─ Delete anonymous cart
    │   │
    │   ├─ Success message
    │   └─► Redirect to next parameter or home
    │
    └─► Form invalid: Display errors
```

---

## API Endpoints

### Product Catalog

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|-----------------|
| GET | `/` | Home page with featured products | None |
| GET | `/products/` | Product list with filtering/search/pagination | None |
| GET | `/product/<slug>/` | Product detail with reviews | None |

### Shopping Cart

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|-----------------|
| GET | `/cart/` | View shopping cart | None (session) |
| POST | `/cart/add/<uuid>/` | Add product to cart (AJAX) | None (session) |
| POST | `/cart/update/<uuid>/` | Update cart item quantity (AJAX) | None (session) |
| POST | `/cart/remove/<uuid>/` | Remove item from cart (AJAX) | None (session) |
| POST | `/cart/coupon/` | Apply coupon code (AJAX) | None (session) |

### Checkout & Order

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|-----------------|
| GET | `/checkout/` | Checkout form (shipping address/method) | Required |
| POST | `/checkout/` | Submit checkout and create order | Required |
| GET | `/checkout/payment/<uuid>/` | Payment form | Required + Order owner |
| POST | `/checkout/payment/<uuid>/` | Process payment | Required + Order owner |
| GET | `/order/confirmation/<uuid>/` | Order confirmation page | Required + Order owner |

### Authentication

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|-----------------|
| GET | `/accounts/register/` | Registration form | None |
| POST | `/accounts/register/` | Submit registration | None |
| GET | `/accounts/login/` | Login form | None |
| POST | `/accounts/login/` | Submit login | None |
| GET | `/accounts/logout/` | Logout | Required |

### User Account

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|-----------------|
| GET | `/account/` | User dashboard | Required |
| GET | `/account/orders/` | Order history | Required |
| GET | `/account/orders/<uuid>/` | Order detail | Required + Order owner |

### Wishlist

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|-----------------|
| GET | `/wishlist/` | View wishlist | Required |
| POST | `/wishlist/add/<uuid>/` | Add to wishlist (AJAX) | Required |
| POST | `/wishlist/remove/<uuid>/` | Remove from wishlist (AJAX) | Required |

### Pages

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|-----------------|
| GET | `/contact/` | Contact form | None |
| POST | `/contact/` | Submit contact message | None |
| GET | `/about/` | About page | None |

---

## Authentication & Authorization

### Custom User Model

```python
CustomUser (extends AbstractUser):
  - email: unique email-based login (instead of username)
  - phone_number: optional phone for order notifications
  - is_verified_email: flag for email verification (optional feature)
  - is_verified_phone: flag for phone verification (optional feature)
  - profile_image: ImageField for profile picture
```

### Decorators

```python
@require_login                    # Redirect to login if not authenticated
@require_staff                    # Require staff status
@require_superuser               # Require superuser status
@require_email_verified          # Require verified email
@require_complete_profile        # Require filled profile fields
@require_order_owner             # Verify user owns the order
@require_product_owner           # Verify user owns the product
@require_ajax                    # Only allow AJAX requests
@require_post / @require_get     # Only allow specific HTTP methods
@rate_limit(max_requests=5)      # Rate limit requests
@handle_exceptions               # Catch and format exceptions
```

### Permission Checking

```python
user_has_permission(user, 'ekartapp.change_product')
user_has_any_permission(user, ['ekartapp.add_product', 'ekartapp.change_product'])
user_owns_cart(user, cart)
user_owns_order(user, order)
```

### Session Management

- Session-based shopping cart for anonymous users
- Automatic cart merging when user logs in
- 30-day session cookie expiration
- CSRF protection on all POST requests
- Secure session cookies in production

---

## Business Logic Layer

### CartService

```python
CartService:
  - get_or_create_cart(request)      # Get cart from session or user
  - add_to_cart(cart, product, qty)  # Add item with stock validation
  - update_item(item, quantity)      # Update quantity
  - remove_item(item)                # Remove from cart
  - merge_carts(user, anon_cart)     # Merge on login
```

### CouponService

```python
CouponService:
  - validate_coupon(code, user, subtotal)  # Check validity
  - calculate_discount(coupon, subtotal)   # Calculate discount amount
  - apply_coupon(cart, coupon)            # Apply to cart
  - remove_coupon(cart)                    # Remove from cart
```

### OrderService

```python
OrderService:
  - create_order_from_cart(cart, address, method)  # @transaction.atomic
  - update_order_status(order, new_status)         # Update with history
  - cancel_order(order)                             # Cancel & restore inventory
```

### PaymentService

```python
PaymentService:
  - create_payment(order, amount, method)  # Create payment object
  - process_payment(payment)               # Call payment gateway
  - refund_payment(payment)                # Process refund
```

### EmailService

```python
EmailService:
  - send_order_confirmation(order)         # Order placed email
  - send_order_status_update(order, status) # Status update email
  - send_review_approval_notification()    # Review approved email
```

### InventoryService

```python
InventoryService:
  - check_stock(product, quantity)    # Validate availability
  - reduce_stock(product, quantity)   # Reduce on order
  - increase_stock(product, quantity) # Restore on cancel
```

### ProductService

```python
ProductService:
  - search_products(query)                    # Full-text search
  - filter_products(filters_dict)            # Complex filtering
  - get_related_products(product, limit=4)   # Same category
```

---

## Email System

### Email Templates

- **Order Confirmation** (`order_confirmation.html`)
  - Order details, items, total, shipping address
  - Tracking link placeholder
  - Next steps message

- **Order Status Update** (`order_status_update.html`)
  - Status change notification
  - Custom notes from admin
  - Tracking number (if shipped)
  - Expected delivery date

- **Review Approval** (`review_approved.html`)
  - Notification that review was published
  - Link to product page
  - Encourage rating other products

### Email Configuration

```python
# settings.py
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'  # Development
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'   # Production
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.environ.get('EMAIL_USER')
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_PASSWORD')
DEFAULT_FROM_EMAIL = 'noreply@nitecaudio.com'
```

### Transactional Email Flow

```python
EmailService.send_order_confirmation(order):
  1. Render HTML from template with order context
  2. Create EmailMessage with HTML content
  3. Send to order.user.email (or order.guest_email)
  4. Log result in system
  5. Handle SMTP errors gracefully
```

---

## Error Handling

### Form Validation Errors

```python
# Returned to user in template with field-level error messages
form.errors = {
    'email': ['User with this email already exists'],
    'password': ['Password must be at least 8 characters']
}
```

### View-Level Error Handling

```python
try:
    order = Order.objects.get(id=order_id)
except Order.DoesNotExist:
    messages.error(request, 'Order not found')
    return redirect('ekartapp:account')

# Custom permission errors
if order.user != request.user:
    messages.error(request, 'Access denied')
    return redirect('ekartapp:account')
```

### AJAX Error Responses

```python
# All AJAX endpoints return JSON
{
    'success': False,
    'error': 'Specific error message',
    'field_errors': {'field': ['error message']}
}
```

### Database Transaction Errors

```python
@transaction.atomic
def create_order_from_cart(cart, address, method):
    # All operations atomic - either all succeed or all rollback
    # Prevents orphaned orders with no items
    # Prevents inventory being reduced without order creation
```

---

## Performance Optimization

### Database Query Optimization

```python
# Use select_related for ForeignKey relationships (1 query)
products = Product.objects.select_related('category', 'brand')

# Use prefetch_related for reverse relationships (2+ queries but optimized)
products = Product.objects.prefetch_related('productimage_set', 'review_set')

# Limit fields with only() to reduce data transfer
products = Product.objects.only('id', 'name', 'price', 'image')

# Use values() for aggregate queries
top_products = Product.objects.values('id', 'name').annotate(
    total_reviews=Count('review')
)

# Use F() for database-level calculations
from django.db.models import F
Product.objects.filter(stock_quantity__lt=10).update(
    is_in_stock=False
)
```

### Caching Strategy

```python
# Cache product detail view for anonymous users
@cache_page_if_public(timeout=3600)
def product_detail_view(request, slug):
    pass

# Cache categories list (rarely changes)
categories = cache.get('all_categories')
if not categories:
    categories = Category.objects.filter(is_active=True)
    cache.set('all_categories', categories, 3600)
```

### Pagination

```python
# Limit queries with pagination
paginator = Paginator(products, 12)  # 12 per page
page_obj = paginator.get_page(request.GET.get('page', 1))
```

### Search Optimization

```python
# Use database search instead of Python-level filtering
from django.db.models import Q
Product.objects.filter(
    Q(name__icontains=query) |
    Q(description__icontains=query) |
    Q(sku__icontains=query)
)
```

---

## Security Considerations

### CSRF Protection

```python
# All POST forms include {% csrf_token %}
# CSRF token automatically validated by Django middleware
# AJAX requests include X-CSRFToken header
```

### SQL Injection Prevention

```python
# Use Django ORM (parameterized queries)
Product.objects.filter(name=user_input)  # Safe

# Never use string concatenation
# BAD: Product.objects.raw(f"SELECT * FROM products WHERE name='{name}'")
# GOOD: Product.objects.filter(name=name)
```

### XSS Prevention

```python
# Template auto-escaping
{{ user_input }}  # Escaped by default

# Mark as safe only when intentional
{{ html_content|safe }}  # Only for trusted content

# Use slugs instead of user input in URLs
/product/awesome-speaker/  # Not /product/1
```

### Password Security

```python
# Use Django's password validators
CustomUserCreationForm extends UserCreationForm
  - Minimum length validation
  - Common password check
  - Numeric-only password rejection
  - Too similar to username rejection

# Password hashing with PBKDF2
password = make_password(raw_password)
```

### Sensitive Data Protection

```python
# Don't log sensitive data
logger.warning(f"Failed payment: {payment_data}")  # BAD

# Store only last 4 digits of card
Payment.card_last_four = card_number[-4:]

# Production should use Stripe tokenization
# Card data never touches server
```

### Input Validation

```python
# Validate all user inputs on server side
# Forms define validation rules
PhoneNumberField(
    validators=[
        RegexValidator(r'^\+?1?\d{9,15}$', 'Invalid phone number')
    ]
)

# Custom validators
def validate_coupon_code(code):
    if not code.isalnum():
        raise ValidationError('Code must be alphanumeric')
```

### Secure Headers

```python
# Production settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
```

---

## Deployment Checklist

### Pre-Deployment Setup

- [ ] Create `.env` file with production secrets
  - `SECRET_KEY` - Generate with `django.core.management.utils.get_random_secret_key()`
  - `DEBUG = False`
  - `ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']`
  - `DATABASE_URL = 'postgresql://user:pass@host/db'`
  - `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`
  - `STRIPE_PUBLIC_KEY` and `STRIPE_SECRET_KEY`

- [ ] Update `settings.py`
  ```python
  DEBUG = False
  SECURE_SSL_REDIRECT = True
  SESSION_COOKIE_SECURE = True
  CSRF_COOKIE_SECURE = True
  SECURE_HSTS_SECONDS = 31536000
  ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '').split(',')
  ```

- [ ] Set up PostgreSQL database
  ```sql
  CREATE DATABASE ecommerce;
  CREATE USER ecommerce_user WITH PASSWORD 'strong_password';
  ALTER ROLE ecommerce_user SET client_encoding TO 'utf8';
  ALTER ROLE ecommerce_user SET default_transaction_isolation TO 'read committed';
  GRANT ALL PRIVILEGES ON DATABASE ecommerce TO ecommerce_user;
  ```

### Deployment Steps

1. **Database Migration**
   ```bash
   python manage.py migrate
   ```

2. **Create Superuser**
   ```bash
   python manage.py createsuperuser
   ```

3. **Collect Static Files**
   ```bash
   python manage.py collectstatic --no-input
   ```

4. **Test Production Settings**
   ```bash
   python manage.py check --deploy
   ```

5. **Set Up Email Service**
   - Configure SMTP or SendGrid
   - Test email sending

6. **Set Up Payment Gateway**
   - Configure Stripe API keys
   - Update PaymentService with Stripe integration

7. **Set Up CDN (Optional)**
   - Configure AWS S3 for static/media files
   - Update STATIC_URL and MEDIA_URL

8. **Set Up Monitoring**
   - Configure error logging (Sentry)
   - Set up performance monitoring (New Relic)
   - Configure uptime monitoring

9. **Set Up Backup**
   - Daily database backups
   - Media file backups
   - Test restore procedures

10. **Security Hardening**
    - Enable firewall rules
    - Set up WAF (Web Application Firewall)
    - Configure rate limiting
    - Enable DDoS protection

### Monitoring & Maintenance

- Daily log review
- Weekly backup verification
- Monthly security updates
- Quarterly performance optimization
- Monitor payment failures
- Track email delivery issues

---

## Development Guide

### Running the Application

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Visit http://localhost:8000
```

### Admin Interface

```
URL: http://localhost:8000/admin
Login: Use superuser credentials created above

Features:
- User management
- Product catalog management
- Order processing with status tracking
- Coupon management
- Review approval workflow
- Bulk actions (mark shipped, deliver, cancel)
- Custom filters and search
```

### Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test ekartapp

# Run with verbosity
python manage.py test ekartapp -v 2

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

### Creating Management Commands

```bash
# Cleanup old carts (run daily via cron)
python manage.py cleanup_old_carts

# Deactivate expired coupons
python manage.py deactivate_expired_coupons

# Send pending order confirmations
python manage.py send_pending_emails
```

---

## API Rate Limiting

Implement rate limiting to prevent abuse:

```python
@rate_limit(max_requests=10, time_window=300)  # 10 requests per 5 minutes
def checkout_view(request):
    pass

@rate_limit(max_requests=5, time_window=3600)  # 5 requests per hour
def contact_view(request):
    pass
```

---

## Future Enhancements

- [ ] Real-time inventory updates with WebSockets
- [ ] Multi-vendor support with seller accounts
- [ ] Advanced search with Elasticsearch
- [ ] Product recommendations with ML
- [ ] Gift cards and vouchers
- [ ] Product variants (size, color, etc.)
- [ ] Order returns and exchanges
- [ ] Customer support ticketing
- [ ] Live chat support
- [ ] Mobile app (React Native)
- [ ] Subscription products
- [ ] Affiliate program
- [ ] Product reviews moderation queue
- [ ] Customer loyalty program
- [ ] Abandoned cart recovery
- [ ] Social media integration
- [ ] Live inventory sync across channels
- [ ] Advanced analytics dashboard

---

## Support & Contribution

For issues or feature requests, please create an issue in the project repository.

For contributions:
1. Create a feature branch
2. Follow Django best practices
3. Write tests for new features
4. Submit pull request with description
5. Ensure all tests pass

---

**Last Updated**: February 2, 2026
**Django Version**: 5.2.5
**Status**: Production Ready
