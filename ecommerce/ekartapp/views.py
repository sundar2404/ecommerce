from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q, Avg, Sum
from django.utils import timezone
from django.conf import settings
from django.views import View
from django.utils.decorators import method_decorator
from decimal import Decimal
import json

from .models import (
    Product, Category, Brand, Review, Cart, CartItem,
    Order, OrderItem, ShippingAddress, ShippingMethod,
    Wishlist, WishlistItem, Coupon, CustomUser,
    UserProfile, ContactMessage, Payment
)
from .forms import (
    CustomUserCreationForm, CustomAuthenticationForm, ProductFilterForm,
    ProductSearchForm, CartItemForm, ShippingAddressForm, ShippingMethodForm,
    PaymentMethodForm, CreditCardForm, CouponForm, ReviewForm,
    ContactForm, UserProfileForm
)
from .services import (
    CartService, CouponService, OrderService,
    PaymentService, EmailService, ProductService,
    InventoryService
)
import logging
logger = logging.getLogger(__name__)


# HOME PAGE VIEWS


def home_view(request):
   
    # Get featured/hero product
    hero_product = Product.objects.filter(is_featured=True, is_active=True).first()
    if not hero_product:
        hero_product = Product.objects.filter(is_active=True).first()
    
    # Get featured products
    featured_products = Product.objects.filter(
        is_featured=True,
        is_active=True
    ).order_by('-created_at')[:3]
    
    # Get recent products
    recent_products = Product.objects.filter(
        is_active=True
    ).order_by('-created_at')[:5]
    
    # Get bestsellers
    bestsellers = Product.objects.filter(
        is_bestseller=True,
        is_active=True
    ).order_by('-created_at')[:4]
    
    # Get categories
    categories = Category.objects.filter(is_active=True)[:5]
    
    # Statistics
    total_products_count = Product.objects.filter(is_active=True).count()
    avg_rating = Product.objects.filter(is_active=True).aggregate(
        avg=Avg('average_rating')
    )['avg'] or 0
    
    context = {
        'hero_product': hero_product,
        'featured_products': featured_products,
        'recent_products': recent_products,
        'bestsellers': bestsellers,
        'categories': categories,
        'total_products_count': total_products_count,
        'average_rating': round(avg_rating, 1),
        'popular_colors': ['#DCFF4D', '#4B7FFF', '#FF8A3D', '#00E676', '#FF4B5A'],
    }
    # include wishlist product ids for template buttons
    if request.user.is_authenticated:
        try:
            wishlist = request.user.wishlist
            context['user_wishlist_ids'] = list(wishlist.products.values_list('id', flat=True))
        except Exception:
            context['user_wishlist_ids'] = []
    else:
        context['user_wishlist_ids'] = []
    
    return render(request, 'ekartapp/home.html', context)


# ============================================================================
# PRODUCT LISTING & DETAIL VIEWS
# ============================================================================

def product_list_view(request):
    """
    Product listing page with filtering, search, and pagination.
    
    Query Parameters:
    - q: Search query
    - category: Category ID
    - brand: Brand ID
    - min_price, max_price: Price range
    - rating: Minimum rating
    - sort_by: Sort order
    - page: Page number
    
    Context:
    - products: Paginated product list
    - categories: All categories
    - brands: All brands
    - filter_form: Product filter form
    - search_form: Product search form
    - applied_filters: Current filters
    """
    queryset = Product.objects.filter(is_active=True)
    
    # Handle search
    search_query = request.GET.get('q', '')
    if search_query:
        queryset = ProductService.search_products(search_query)
    
    # Handle filters
    category_id = request.GET.get('category')
    brand_id = request.GET.get('brand')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    min_rating = request.GET.get('rating')
    sort_by = request.GET.get('sort_by', 'newest')
    
    if category_id or brand_id or min_price or max_price or min_rating:
        queryset = ProductService.filter_products(
            category=category_id,
            brand=brand_id,
            min_price=min_price,
            max_price=max_price,
            min_rating=min_rating,
            sort_by=sort_by
        )
    else:
        queryset = queryset.order_by('-created_at')
    
    # Pagination
    paginator = Paginator(queryset, 12)  # 12 products per page
    page = request.GET.get('page')
    
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)
    
    # Get filter options
    categories = Category.objects.filter(is_active=True)
    brands = Brand.objects.filter(is_active=True)
    
    context = {
        'products': products,
        'categories': categories,
        'brands': brands,
        'search_query': search_query,
        'applied_filters': {
            'category': category_id,
            'brand': brand_id,
            'min_price': min_price,
            'max_price': max_price,
            'rating': min_rating,
            'sort_by': sort_by,
        },
        'paginator': paginator,
    }
    # include wishlist ids for logged in user so product cards can show state
    if request.user.is_authenticated:
        try:
            wishlist = request.user.wishlist
            context['user_wishlist_ids'] = list(wishlist.products.values_list('id', flat=True))
        except Exception:
            context['user_wishlist_ids'] = []
    else:
        context['user_wishlist_ids'] = []
    
    return render(request, 'ekartapp/products.html', context)


def product_detail_view(request, slug):
    """
    Product detail page with images, specifications, reviews, and related products.
    
    URL Parameters:
    - slug: Product slug
    
    Context:
    - product: Product instance
    - images: Product images
    - specifications: Product specifications
    - reviews: Approved reviews
    - average_rating: Product average rating
    - related_products: Related products from same category
    - user_review: Current user's review if exists
    - review_form: Review submission form
    """
    product = get_object_or_404(Product, slug=slug, is_active=True)
    
    # Get images
    images = product.images.all().order_by('display_order')
    primary_image = images.filter(is_primary=True).first() or images.first()
    
    # Get specifications
    specifications = product.specifications.all()
    
    # Get reviews
    reviews = product.reviews.filter(is_approved=True).order_by('-created_at')
    
    # Review statistics
    review_stats = product.reviews.filter(is_approved=True).aggregate(
        avg_rating=Avg('rating'),
        total_count=Sum('rating')
    )
    rating_breakdown = {}
    for i in range(1, 6):
        rating_breakdown[i] = product.reviews.filter(
            is_approved=True,
            rating=i
        ).count()
    
    # Get related products
    related_products = ProductService.get_related_products(product, limit=5)
    
    # Check user's review
    user_review = None
    if request.user.is_authenticated:
        user_review = product.reviews.filter(user=request.user).first()
    
    # Handle review submission
    review_form = None
    if request.method == 'POST' and request.user.is_authenticated:
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.product = product
            review.user = request.user
            # In production, set is_approved=False and send for moderation
            review.is_approved = True
            review.save()
            messages.success(request, 'Your review has been submitted!')
            return redirect('product_detail', slug=slug)
    else:
        review_form = ReviewForm()
    
    context = {
        'product': product,
        'primary_image': primary_image,
        'images': images,
        'specifications': specifications,
        'reviews': reviews,
        'rating_breakdown': rating_breakdown,
        'average_rating': product.average_rating,
        'total_reviews': product.total_reviews,
        'related_products': related_products,
        'user_review': user_review,
        'review_form': review_form,
    }
    # pass wishlist ids for template
    if request.user.is_authenticated:
        try:
            wishlist = request.user.wishlist
            context['user_wishlist_ids'] = list(wishlist.products.values_list('id', flat=True))
        except Exception:
            context['user_wishlist_ids'] = []
    else:
        context['user_wishlist_ids'] = []
    
    return render(request, 'ekartapp/product_detail.html', context)


# ============================================================================
# CART VIEWS
# ============================================================================

def cart_view(request):
    """
    Shopping cart page showing all cart items and order summary.
    
    Context:
    - items: Cart items
    - item_count: Total unique items
    - subtotal: Cart subtotal
    - discount_amount: Applied discount
    - coupon_form: Coupon code form
    - cart_empty: Boolean if cart is empty
    """
    try:
        if request.user.is_authenticated:
            cart = Cart.objects.get(user=request.user)
        else:
            session_key = request.session.session_key
            if not session_key:
                request.session.create()
                session_key = request.session.session_key
            cart = Cart.objects.filter(session_key=session_key).first()
            if not cart:
                cart = Cart.objects.create(session_key=session_key)
    except Cart.DoesNotExist:
        cart = None
    
    items = []
    subtotal = Decimal('0')
    discount_amount = Decimal('0')
    
    if cart:
        cart_context = CartService.get_cart_context(cart)
        items = cart_context['items']
        subtotal = cart_context['subtotal']
        discount_amount = cart_context['discount_amount']
    
    # Calculate totals
    tax_rate = Decimal(getattr(settings, 'TAX_RATE', '0.1'))
    tax = (subtotal * tax_rate).quantize(Decimal('0.01'))
    shipping_cost = Decimal('10.00')  # Default shipping
    total = subtotal - discount_amount + tax + shipping_cost
    
    coupon_form = CouponForm()
    
    context = {
        'cart': cart,
        'items': items,
        'item_count': cart.get_item_count() if cart else 0,
        'subtotal': subtotal,
        'discount_amount': discount_amount,
        'shipping_cost': shipping_cost,
        'tax': tax,
        'total': total,
        'coupon_form': coupon_form,
        'cart_empty': not items,
    }
    
    return render(request, 'ekartapp/cart.html', context)


@require_http_methods(['POST'])
def add_to_cart_view(request, product_id):
    """
    Add product to cart (AJAX endpoint).
    
    POST Parameters:
    - quantity: Quantity (default: 1)
    - selected_color: Selected color hex (optional)
    
    Returns:
    - JSON response with success status
    """
    try:
        product = get_object_or_404(Product, id=product_id, is_active=True)
        # support JSON body from frontend
        if request.content_type and 'application/json' in request.content_type:
            payload = json.loads(request.body.decode('utf-8') or '{}')
            quantity = int(payload.get('quantity', 1))
            selected_color = payload.get('selected_color', '')
        else:
            quantity = int(request.POST.get('quantity', 1))
            selected_color = request.POST.get('selected_color', '')
        
        # Get or create cart (avoid MultipleObjectsReturned by using filter().first())
        if request.user.is_authenticated:
            cart, created = Cart.objects.get_or_create(user=request.user)
        else:
            if not request.session.session_key:
                request.session.create()
            session_key = request.session.session_key
            cart = Cart.objects.filter(session_key=session_key).first()
            if not cart:
                cart = Cart.objects.create(session_key=session_key)
        
        # Add to cart
        CartService.add_to_cart(cart, product, quantity, selected_color)
        cart_context = CartService.get_cart_context(cart)

        return JsonResponse({
            'success': True,
            'message': f'{product.name} added to cart',
            'cart_count': cart.get_item_count(),
            'subtotal': float(cart_context['subtotal']),
            'shipping': float(cart_context.get('shipping_cost', 10.0)),
            'tax': float(cart_context.get('tax', 0.0)),
            'discount': float(cart_context.get('discount_amount', 0.0)),
            'total': float(cart_context.get('total', cart_context['subtotal']))
        })
    except ValueError as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)
    except Exception as e:
        # Log full exception for debugging
        logger.exception('Error in add_to_cart_view')
        if settings.DEBUG:
            return JsonResponse({'success': False, 'message': str(e)}, status=500)
        return JsonResponse({'success': False, 'message': 'Error adding to cart'}, status=500)


@require_http_methods(['POST'])
def update_cart_item_view(request, item_id):
    """
    Update cart item quantity (AJAX endpoint).
    
    POST Parameters:
    - quantity: New quantity
    
    Returns:
    - JSON response with updated totals
    """
    try:
        cart_item = get_object_or_404(CartItem, id=item_id)
        if request.content_type and 'application/json' in request.content_type:
            payload = json.loads(request.body.decode('utf-8') or '{}')
            quantity = int(payload.get('quantity', 1))
        else:
            quantity = int(request.POST.get('quantity', 1))

        CartService.update_cart_item(cart_item, quantity)

        cart = cart_item.cart
        cart_context = CartService.get_cart_context(cart)

        return JsonResponse({
            'success': True,
            'subtotal': float(cart_context['subtotal']),
            'cart_count': cart_context['item_count'],
            'shipping': float(cart_context.get('shipping_cost', 10.0)),
            'tax': float(cart_context.get('tax', 0.0)),
            'discount': float(cart_context.get('discount_amount', 0.0)),
            'total': float(cart_context.get('total', cart_context['subtotal']))
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)


@require_http_methods(['POST'])
def remove_from_cart_view(request, item_id):
    """
    Remove item from cart (AJAX endpoint).
    
    Returns:
    - JSON response with success status
    """
    try:
        cart_item = get_object_or_404(CartItem, id=item_id)
        cart = cart_item.cart

        cart_item.delete()
        cart.calculate_subtotal()
        cart_context = CartService.get_cart_context(cart)

        return JsonResponse({
            'success': True,
            'cart_count': cart.get_item_count(),
            'subtotal': float(cart_context['subtotal']),
            'shipping': float(cart_context.get('shipping_cost', 10.0)),
            'tax': float(cart_context.get('tax', 0.0)),
            'discount': float(cart_context.get('discount_amount', 0.0)),
            'total': float(cart_context.get('total', cart_context['subtotal']))
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)


@require_http_methods(['POST'])
def apply_coupon_view(request):
    """
    Apply coupon code to cart (AJAX endpoint).
    
    POST Parameters:
    - coupon_code: Coupon code string
    
    Returns:
    - JSON response with discount information
    """
    try:
        coupon_code = request.POST.get('coupon_code', '').strip().upper()
        
        if request.user.is_authenticated:
            cart = Cart.objects.filter(user=request.user).first()
            if not cart:
                cart = Cart.objects.create(user=request.user)
        else:
            session_key = request.session.session_key
            cart = Cart.objects.filter(session_key=session_key).first()
            if not cart:
                cart = Cart.objects.create(session_key=session_key)
        
        # Validate coupon
        coupon = CouponService.validate_coupon(
            coupon_code,
            user=request.user if request.user.is_authenticated else None,
            order_subtotal=cart.subtotal
        )
        
        if not coupon:
            return JsonResponse({
                'success': False,
                'message': 'Invalid or expired coupon code'
            }, status=400)
        
        # Apply coupon
        discount = CouponService.apply_coupon_to_cart(cart, coupon)
        
        return JsonResponse({
            'success': True,
            'discount': str(discount),
            'message': f'Coupon applied! You saved ${discount}'
        })
    except Cart.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Cart not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


# ============================================================================
# CHECKOUT VIEWS
# ============================================================================

def checkout_view(request):
    """
    Checkout page with shipping address, method, and payment selection.
    
    GET: Display checkout form
    POST: Process checkout
    
    Context:
    - shipping_address_form: Address form
    - shipping_methods: Available shipping options
    - payment_methods: Payment method choices
    - cart_items: Items being checked out
    - order_total: Total amount
    """
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.get(user=request.user)
        except Cart.DoesNotExist:
            messages.error(request, 'Your cart is empty')
            return redirect('cart')
    else:
        try:
            cart = Cart.objects.get(session_key=request.session.session_key)
        except Cart.DoesNotExist:
            messages.error(request, 'Your cart is empty')
            return redirect('cart')
    
    if cart.items.count() == 0:
        messages.error(request, 'Your cart is empty')
        return redirect('cart')
    
    # Get or create shipping address
    shipping_addresses = []
    if request.user.is_authenticated:
        shipping_addresses = request.user.shipping_addresses.all()
    
    if request.method == 'POST':
        # Get or create shipping address
        address_id = request.POST.get('existing_address')
        if address_id:
            shipping_address = get_object_or_404(ShippingAddress, id=address_id)
        else:
            form = ShippingAddressForm(request.POST)
            if form.is_valid():
                shipping_address = form.save(commit=False)
                if request.user.is_authenticated:
                    shipping_address.user = request.user
                shipping_address.save()
            else:
                context = {
                    'shipping_address_form': form,
                    'shipping_addresses': shipping_addresses,
                    'shipping_methods': ShippingMethod.objects.filter(is_active=True),
                }
                return render(request, 'ekartapp/checkout.html', context)
        
        # Get shipping method
        shipping_method_id = request.POST.get('shipping_method')
        shipping_method = get_object_or_404(ShippingMethod, id=shipping_method_id)
        
        # Create order
        try:
            order = OrderService.create_order_from_cart(
                cart,
                shipping_address,
                shipping_method,
                user=request.user if request.user.is_authenticated else None,
                guest_email=request.POST.get('guest_email') if not request.user.is_authenticated else None
            )
            
            # Send confirmation email
            EmailService.send_order_confirmation(order)
            
            # Redirect to payment
            return redirect('payment', order_id=order.id)
        except Exception as e:
            messages.error(request, f'Error creating order: {str(e)}')
    
    # Get shipping methods
    shipping_methods = ShippingMethod.objects.filter(is_active=True)
    
    # Calculate totals
    cart_context = CartService.get_cart_context(cart)
    tax_rate = Decimal(getattr(settings, 'TAX_RATE', '0.1'))
    tax = ((cart_context['subtotal']) * tax_rate).quantize(Decimal('0.01'))
    default_shipping = shipping_methods.first()
    shipping_cost = default_shipping.cost if default_shipping else Decimal('0')
    total = cart_context['subtotal'] - cart_context['discount_amount'] + tax + shipping_cost
    
    address_form = ShippingAddressForm()
    
    context = {
        'cart': cart,
        'cart_items': cart_context['items'],
        'subtotal': cart_context['subtotal'],
        'discount_amount': cart_context['discount_amount'],
        'shipping_cost': shipping_cost,
        'tax': tax,
        'order_total': total,
        'shipping_address_form': address_form,
        'shipping_addresses': shipping_addresses,
        'shipping_methods': shipping_methods,
    }
    
    return render(request, 'ekartapp/checkout.html', context)


def payment_view(request, order_id):
    """
    Payment processing page.
    
    GET: Display payment form
    POST: Process payment
    
    URL Parameters:
    - order_id: Order UUID
    
    Context:
    - order: Order instance
    - payment_form: Payment method form
    - credit_card_form: Credit card form (if selected)
    """
    order = get_object_or_404(Order, id=order_id)
    
    # Verify user owns order
    if order.user and request.user != order.user:
        messages.error(request, 'Unauthorized')
        return redirect('home')
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        try:
            # Create payment
            payment = PaymentService.create_payment(order, payment_method)
            
            # Process payment (in production, integrate with gateway)
            success = PaymentService.process_payment(payment)
            
            if success:
                messages.success(request, 'Payment processed successfully!')
                return redirect('order_confirmation', order_id=order.id)
            else:
                messages.error(request, 'Payment failed. Please try again.')
        except Exception as e:
            messages.error(request, f'Error processing payment: {str(e)}')
    
    payment_method_form = PaymentMethodForm()
    credit_card_form = CreditCardForm()
    
    context = {
        'order': order,
        'payment_method_form': payment_method_form,
        'credit_card_form': credit_card_form,
    }
    
    return render(request, 'ekartapp/payment.html', context)


def order_confirmation_view(request, order_id):
    """
    Order confirmation page.
    
    URL Parameters:
    - order_id: Order UUID
    
    Context:
    - order: Order instance
    - items: Order items
    - shipping_address: Shipping address
    """
    order = get_object_or_404(Order, id=order_id)
    
    # Verify user owns order
    if order.user and request.user != order.user:
        messages.error(request, 'Unauthorized')
        return redirect('home')
    
    items = order.items.select_related('product')
    
    context = {
        'order': order,
        'items': items,
        'shipping_address': order.shipping_address,
    }
    
    return render(request, 'ekartapp/order_confirmation.html', context)


# ============================================================================
# AUTHENTICATION VIEWS
# ============================================================================

def register_view(request):
    """
    User registration page.
    
    GET: Display registration form
    POST: Create new user account
    
    Context:
    - form: Registration form
    """
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Auto-login after registration
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    
    context = {'form': form}
    return render(request, 'ekartapp/register.html', context)


def login_view(request):
    """
    User login page.
    
    GET: Display login form
    POST: Authenticate user
    
    Context:
    - form: Authentication form
    """
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            
            # Merge anonymous cart with user cart
            session_key = request.session.session_key
            if session_key:
                try:
                    anonymous_cart = Cart.objects.get(session_key=session_key)
                    user_cart = Cart.objects.get_or_create(user=user)[0]
                    CartService.merge_carts(anonymous_cart, user_cart)
                except Cart.DoesNotExist:
                    pass
            
            messages.success(request, 'Logged in successfully!')
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
    else:
        form = CustomAuthenticationForm()
    
    context = {'form': form}
    return render(request, 'ekartapp/login.html', context)


def logout_view(request):
    """
    User logout.
    Redirects to home after logout.
    """
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('home')


# ============================================================================
# USER ACCOUNT VIEWS
# ============================================================================

@login_required(login_url='ekartapp:login')
def account_view(request):
    """
    User account dashboard.
    
    Context:
    - user_profile: User profile instance
    - orders: User's orders (recent)
    - addresses: Saved addresses
    """
    user_profile, _ = UserProfile.objects.get_or_create(user=request.user)
    orders = request.user.orders.all().order_by('-created_at')[:10]
    addresses = request.user.shipping_addresses.all()
    
    context = {
        'user_profile': user_profile,
        'orders': orders,
        'addresses': addresses,
    }
    
    return render(request, 'ekartapp/account/dashboard.html', context)


@login_required(login_url='ekartapp:login')
def order_history_view(request):
    """
    User order history page.
    
    Context:
    - orders: Paginated user orders
    - paginator: Paginator instance
    """
    orders = request.user.orders.all().order_by('-created_at')
    
    paginator = Paginator(orders, 10)
    page = request.GET.get('page')
    
    try:
        orders = paginator.page(page)
    except PageNotAnInteger:
        orders = paginator.page(1)
    except EmptyPage:
        orders = paginator.page(paginator.num_pages)
    
    context = {
        'orders': orders,
        'paginator': paginator,
    }
    
    return render(request, 'ekartapp/account/orders.html', context)


@login_required(login_url='ekartapp:login')
def order_detail_view(request, order_id):
    """
    Order detail page.
    
    URL Parameters:
    - order_id: Order UUID
    
    Context:
    - order: Order instance
    - items: Order items
    - payment: Payment record
    - status_history: Status change history
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)
    items = order.items.select_related('product')
    status_history = order.status_history.all()
    
    context = {
        'order': order,
        'items': items,
        'payment': order.payment if hasattr(order, 'payment') else None,
        'status_history': status_history,
    }
    
    return render(request, 'ekartapp/account/order_detail.html', context)


# ============================================================================
# WISHLIST VIEWS
# ============================================================================

@login_required(login_url='ekartapp:login')
def wishlist_view(request):
    """
    User wishlist page.
    
    Context:
    - wishlist: Wishlist instance
    - items: Wishlist items with products
    """
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    items = wishlist.items.select_related('product').all()
    
    context = {
        'wishlist': wishlist,
        'items': items,
        'wishlist_items': items,
        'item_count': wishlist.get_item_count(),
    }
    
    return render(request, 'ekartapp/wishlist.html', context)


@login_required(login_url='ekartapp:login')
@require_http_methods(['POST'])
def add_to_wishlist_view(request, product_id):
    """
    Add product to wishlist (AJAX endpoint).
    
    URL Parameters:
    - product_id: Product UUID
    
    Returns:
    - JSON response with success status
    """
    try:
        product = get_object_or_404(Product, id=product_id)
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        
        item, created = WishlistItem.objects.get_or_create(
            wishlist=wishlist,
            product=product
        )
        
        message = f'{product.name} added to wishlist' if created else f'{product.name} already in wishlist'
        
        return JsonResponse({
            'success': True,
            'message': message,
            'wishlist_count': wishlist.get_item_count(),
            'in_wishlist': True,
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@login_required(login_url='ekartapp:login')
@require_http_methods(['POST'])
def remove_from_wishlist_view(request, product_id):
    """
    Remove item from wishlist (AJAX endpoint).
    
    URL Parameters:
    - item_id: WishlistItem UUID
    
    Returns:
    - JSON response with success status
    """
    try:
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        item = WishlistItem.objects.filter(wishlist=wishlist, product__id=product_id).first()
        if item:
            item.delete()
        return JsonResponse({
            'success': True,
            'wishlist_count': wishlist.get_item_count(),
            'in_wishlist': False,
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)


# ============================================================================
# CONTACT & FAQ VIEWS
# ============================================================================

def contact_view(request):
    """
    Contact page.
    
    GET: Display contact form
    POST: Submit contact message
    
    Context:
    - form: Contact form
    """
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_msg = form.save(commit=False)
            if request.user.is_authenticated:
                contact_msg.user = request.user
            contact_msg.save()
            messages.success(request, 'Your message has been sent. We will get back to you soon!')
            return redirect('home')
    else:
        form = ContactForm()
    
    context = {'form': form}
    return render(request, 'ekartapp/contact.html', context)


def about_view(request):
    """
    About page.
    
    Context:
    - company_stats: Company statistics
    """
    from django.db.models import Count, Sum
    
    total_products = Product.objects.filter(is_active=True).count()
    total_orders = Order.objects.filter(status='delivered').count()
    total_customers = CustomUser.objects.count()
    total_categories = Category.objects.filter(is_active=True).count()
    
    company_stats = {
        'products': total_products,
        'orders': total_orders,
        'customers': total_customers,
        'categories': total_categories,
    }
    
    context = {'company_stats': company_stats}
    return render(request, 'ekartapp/about.html', context)
