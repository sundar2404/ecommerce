"""
URL routing for ekartapp (main application).

URL patterns are organized by functionality:
- Product catalog (home, products, product detail)
- Shopping cart
- Checkout and payment
- User authentication and account
- Wishlist
- Contact and pages
"""

from django.urls import path
from . import views

app_name = 'ekartapp'

urlpatterns = [
    # ========================================================================
    # PRODUCT CATALOG URLS
    # ========================================================================
    
    # Home page
    path('', views.home_view, name='home'),
    
    # Product listing with filters and search
    path('products/', views.product_list_view, name='product_list'),
    
    # Product detail page
    path('product/<slug:slug>/', views.product_detail_view, name='product_detail'),
    
    # ========================================================================
    # CART & CHECKOUT URLS
    # ========================================================================
    
    # Shopping cart
    path('cart/', views.cart_view, name='cart'),
    
    # Add to cart (AJAX)
    path('cart/add/<uuid:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    
    # Update cart item quantity (AJAX)
    path('cart/update/<uuid:item_id>/', views.update_cart_item_view, name='update_cart_item'),
    
    # Remove from cart (AJAX)
    path('cart/remove/<uuid:item_id>/', views.remove_from_cart_view, name='remove_from_cart'),
    
    # Apply coupon (AJAX)
    path('cart/coupon/', views.apply_coupon_view, name='apply_coupon'),
    
    # Checkout
    path('checkout/', views.checkout_view, name='checkout'),
    
    # Payment processing
    path('checkout/payment/<uuid:order_id>/', views.payment_view, name='payment'),
    
    # Order confirmation
    path('order/confirmation/<uuid:order_id>/', views.order_confirmation_view, name='order_confirmation'),
    
    # ========================================================================
    # AUTHENTICATION URLS
    # ========================================================================
    
    # Register
    path('accounts/register/', views.register_view, name='register'),
    
    # Login
    path('accounts/login/', views.login_view, name='login'),
    
    # Logout
    path('accounts/logout/', views.logout_view, name='logout'),
    
    # ========================================================================
    # USER ACCOUNT URLS
    # ========================================================================
    
    # Account dashboard
    path('account/', views.account_view, name='account'),
    
    # Order history
    path('account/orders/', views.order_history_view, name='order_history'),
    
    # Order detail
    path('account/orders/<uuid:order_id>/', views.order_detail_view, name='order_detail'),
    
    # ========================================================================
    # WISHLIST URLS
    # ========================================================================
    
    # Wishlist page
    path('wishlist/', views.wishlist_view, name='wishlist'),
    
    # Add to wishlist (AJAX)
    path('wishlist/add/<uuid:product_id>/', views.add_to_wishlist_view, name='add_to_wishlist'),
    
    # Remove from wishlist (AJAX)
    path('wishlist/remove/<uuid:product_id>/', views.remove_from_wishlist_view, name='remove_from_wishlist'),
    
    # ========================================================================
    # CONTACT & PAGES URLS
    # ========================================================================
    
    # Contact page
    path('contact/', views.contact_view, name='contact'),
    
    # About page
    path('about/', views.about_view, name='about'),
]


