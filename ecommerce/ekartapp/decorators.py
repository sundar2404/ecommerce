"""
Custom decorators for the e-commerce application.

Provides:
- Authentication decorators (@require_login, @require_staff)
- Permission decorators (@require_order_owner, @require_product_owner)
- HTTP method decorators (@require_ajax, @require_post, @require_get)
- Permission checking utilities
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib.auth.decorators import user_passes_test
from django.views.decorators.http import require_http_methods
from django.urls import reverse
from django.utils.decorators import method_decorator
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# AUTHENTICATION DECORATORS
# ============================================================================

def require_login(view_func):
    """
    Requires user to be logged in. Redirects to login page if not.
    
    Usage:
        @require_login
        def protected_view(request):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please log in to access this page.')
            return redirect(f"{reverse('ekartapp:login')}?next={request.path}")
        return view_func(request, *args, **kwargs)
    return wrapper


def require_staff(view_func):
    """
    Requires user to be staff member. Redirects to login if not.
    
    Usage:
        @require_staff
        def admin_view(request):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            messages.error(request, 'You do not have permission to access this page.')
            logger.warning(f"Unauthorized staff access attempt by {request.user}")
            return redirect('ekartapp:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def require_superuser(view_func):
    """
    Requires user to be superuser. Returns 403 if not.
    
    Usage:
        @require_superuser
        def super_admin_view(request):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_superuser:
            logger.warning(f"Unauthorized superuser access attempt by {request.user}")
            return HttpResponseForbidden('You do not have permission to access this resource.')
        return view_func(request, *args, **kwargs)
    return wrapper


# ============================================================================
# OWNERSHIP DECORATORS
# ============================================================================

def require_order_owner(view_func):
    """
    Requires user to be the owner of the order being accessed.
    
    Checks that the order's user matches the authenticated user.
    For function-based views accepting order_id as URL parameter.
    
    Usage:
        @require_order_owner
        def order_detail_view(request, order_id):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        from .models import Order
        
        if not request.user.is_authenticated:
            messages.warning(request, 'Please log in to view orders.')
            return redirect(f"{reverse('ekartapp:login')}?next={request.path}")
        
        try:
            order_id = kwargs.get('order_id')
            order = Order.objects.get(id=order_id)
            
            # Check if user owns the order
            if order.user != request.user:
                logger.warning(f"Unauthorized order access by {request.user} for order {order_id}")
                messages.error(request, 'You do not have permission to view this order.')
                return redirect('ekartapp:account')
            
            # Add order to request for use in view
            request.order = order
            return view_func(request, *args, **kwargs)
            
        except Order.DoesNotExist:
            messages.error(request, 'Order not found.')
            return redirect('ekartapp:account')
        except Exception as e:
            logger.error(f"Error in require_order_owner: {str(e)}")
            messages.error(request, 'An error occurred while accessing your order.')
            return redirect('ekartapp:account')
    
    return wrapper


def require_product_owner(view_func):
    """
    Requires user to be the owner of a product (seller).
    
    For multi-vendor scenarios where products have sellers.
    
    Usage:
        @require_product_owner
        def edit_product_view(request, product_id):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        from .models import Product
        
        if not request.user.is_authenticated:
            return redirect('ekartapp:login')
        
        try:
            product_id = kwargs.get('product_id')
            product = Product.objects.get(id=product_id)
            
            # Check if user is the product owner (if applicable)
            # This is a placeholder for multi-vendor scenarios
            if not request.user.is_staff:
                logger.warning(f"Unauthorized product access by {request.user}")
                messages.error(request, 'You do not have permission to edit this product.')
                return redirect('ekartapp:home')
            
            request.product = product
            return view_func(request, *args, **kwargs)
            
        except Product.DoesNotExist:
            messages.error(request, 'Product not found.')
            return redirect('ekartapp:home')
    
    return wrapper


# ============================================================================
# HTTP METHOD DECORATORS
# ============================================================================

def require_ajax(view_func):
    """
    Requires request to be AJAX (XMLHttpRequest).
    
    Returns 400 Bad Request if not AJAX.
    
    Usage:
        @require_ajax
        def api_endpoint(request):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            logger.warning(f"Non-AJAX access to {request.path} by {request.user}")
            return JsonResponse({'error': 'This endpoint requires AJAX.'}, status=400)
        return view_func(request, *args, **kwargs)
    return wrapper


def require_post(view_func):
    """
    Requires request method to be POST.
    
    Returns 405 Method Not Allowed if not POST.
    
    Usage:
        @require_post
        def form_submission_view(request):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.method != 'POST':
            logger.warning(f"Invalid HTTP method {request.method} for {request.path}")
            return JsonResponse({'error': 'Only POST requests are allowed.'}, status=405)
        return view_func(request, *args, **kwargs)
    return wrapper


def require_get(view_func):
    """
    Requires request method to be GET.
    
    Returns 405 Method Not Allowed if not GET.
    
    Usage:
        @require_get
        def data_fetch_view(request):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.method != 'GET':
            return JsonResponse({'error': 'Only GET requests are allowed.'}, status=405)
        return view_func(request, *args, **kwargs)
    return wrapper


# ============================================================================
# PERMISSION DECORATORS
# ============================================================================

def require_email_verified(view_func):
    """
    Requires user's email to be verified.
    
    Redirects to email verification page if not verified.
    
    Usage:
        @require_email_verified
        def protected_view(request):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('ekartapp:login')
        
        if not request.user.is_verified_email:
            messages.warning(request, 'Please verify your email to access this feature.')
            return redirect('ekartapp:verify_email')
        
        return view_func(request, *args, **kwargs)
    return wrapper


def require_complete_profile(view_func):
    """
    Requires user to have a complete profile (name, email, phone).
    
    Redirects to profile completion page if incomplete.
    
    Usage:
        @require_complete_profile
        def checkout_view(request):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('ekartapp:login')
        
        if not request.user.first_name or not request.user.last_name or not request.user.phone_number:
            messages.info(request, 'Please complete your profile before proceeding.')
            return redirect('ekartapp:account')
        
        return view_func(request, *args, **kwargs)
    return wrapper


# ============================================================================
# RATE LIMITING DECORATORS
# ============================================================================

def rate_limit(max_requests=10, time_window=60):
    """
    Rate limit decorator to prevent abuse.
    
    Limits requests to max_requests per time_window (in seconds).
    Stores attempt count in session.
    
    Usage:
        @rate_limit(max_requests=5, time_window=300)
        def api_endpoint(request):
            pass
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            from django.utils import timezone
            import hashlib
            
            # Create unique key for this user/IP
            if request.user.is_authenticated:
                key = f"rate_limit_{request.user.id}_{request.path}"
            else:
                key = f"rate_limit_{request.META.get('REMOTE_ADDR')}_{request.path}"
            
            # Get session data
            now = timezone.now().timestamp()
            attempts = request.session.get(key, [])
            
            # Remove old attempts outside time window
            attempts = [t for t in attempts if now - t < time_window]
            
            # Check if rate limited
            if len(attempts) >= max_requests:
                logger.warning(f"Rate limit exceeded for {key}")
                return JsonResponse(
                    {'error': 'Too many requests. Please try again later.'},
                    status=429
                )
            
            # Record this attempt
            attempts.append(now)
            request.session[key] = attempts
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


# ============================================================================
# EXCEPTION HANDLING DECORATORS
# ============================================================================

def handle_exceptions(view_func):
    """
    Catches exceptions and returns appropriate error responses.
    
    For API endpoints, returns JSON errors.
    For regular views, shows error messages.
    
    Usage:
        @handle_exceptions
        def risky_view(request):
            pass
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        try:
            return view_func(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Exception in {view_func.__name__}: {str(e)}", exc_info=True)
            
            # Check if AJAX request
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse(
                    {'error': 'An error occurred. Please try again.'},
                    status=500
                )
            else:
                messages.error(request, 'An error occurred. Please try again.')
                return redirect('ekartapp:home')
    
    return wrapper


# ============================================================================
# CACHE DECORATORS
# ============================================================================

def cache_page_if_public(timeout=3600):
    """
    Caches page only if user is not authenticated.
    
    Prevents caching of personalized content.
    
    Usage:
        @cache_page_if_public(timeout=3600)
        def public_page_view(request):
            pass
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            from django.views.decorators.cache import cache_page
            
            # Don't cache for authenticated users
            if request.user.is_authenticated:
                return view_func(request, *args, **kwargs)
            
            # Cache for anonymous users
            cached_view = cache_page(timeout)(view_func)
            return cached_view(request, *args, **kwargs)
        return wrapper
    return decorator


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def user_has_permission(user, permission_string):
    """
    Check if user has a specific permission.
    
    Args:
        user: Django User instance
        permission_string: 'app_label.permission_codename' (e.g., 'ekartapp.add_product')
    
    Returns:
        bool: True if user has permission, False otherwise
    """
    if not user.is_authenticated:
        return False
    
    if user.is_superuser:
        return True
    
    return user.has_perm(permission_string)


def user_has_any_permission(user, permissions):
    """
    Check if user has any of the specified permissions.
    
    Args:
        user: Django User instance
        permissions: List of permission strings
    
    Returns:
        bool: True if user has any permission, False otherwise
    """
    if not user.is_authenticated:
        return False
    
    if user.is_superuser:
        return True
    
    return any(user.has_perm(perm) for perm in permissions)


def user_owns_cart(user, cart):
    """
    Check if user owns a specific cart.
    
    Args:
        user: Django User instance
        cart: Cart instance
    
    Returns:
        bool: True if user owns cart, False otherwise
    """
    if not user.is_authenticated:
        return False
    
    return cart.user == user


def user_owns_order(user, order):
    """
    Check if user owns a specific order.
    
    Args:
        user: Django User instance
        order: Order instance
    
    Returns:
        bool: True if user owns order, False otherwise
    """
    if not user.is_authenticated:
        return False
    
    return order.user == user
