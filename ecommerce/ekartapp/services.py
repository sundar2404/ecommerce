"""
Utility services and helper functions for the e-commerce application.

This module contains business logic for:
- Cart management (session and user-based)
- Order processing
- Payment handling
- Email notifications
- Coupon validation
- Inventory management
"""

from decimal import Decimal
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from django.utils import timezone
from django.db import transaction
from .models import (
    Cart, CartItem, Order, OrderItem, OrderStatusHistory,
    Product, Coupon, ShippingMethod, Payment, CustomUser,
    ShippingAddress
)
import uuid
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# CART MANAGEMENT SERVICES
# ============================================================================

class CartService:
    """
    Service for managing shopping cart operations.
    Supports both session-based (anonymous) and user-based carts.
    """

    @staticmethod
    def get_or_create_cart(user=None, session_key=None):
        """
        Get or create a cart for user or session.
        
        Args:
            user: CustomUser instance (optional)
            session_key: Session key for anonymous users (optional)
        
        Returns:
            Cart instance
        """
        if user and user.is_authenticated:
            cart, created = Cart.objects.get_or_create(user=user)
        else:
            if not session_key:
                raise ValueError("Either user or session_key must be provided")
            cart, created = Cart.objects.get_or_create(session_key=session_key)
        
        return cart

    @staticmethod
    def add_to_cart(cart, product, quantity=1, selected_color=None):
        """
        Add item to cart or update quantity if exists.
        
        Args:
            cart: Cart instance
            product: Product instance
            quantity: Quantity to add (default: 1)
            selected_color: Selected color hex code (optional)
        
        Returns:
            CartItem instance
        """
        # Check stock availability
        if product.stock_quantity < quantity:
            raise ValueError(f"Only {product.stock_quantity} items in stock")
        
        # Try to get existing cart item
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            selected_color=selected_color or '',
            defaults={'quantity': quantity, 'price_at_add': product.get_display_price()}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        cart.calculate_subtotal()
        return cart_item

    @staticmethod
    def update_cart_item(cart_item, quantity):
        """
        Update quantity of cart item.
        
        Args:
            cart_item: CartItem instance
            quantity: New quantity
        """
        if quantity < 1:
            cart_item.delete()
        elif quantity > cart_item.product.stock_quantity:
            raise ValueError(f"Only {cart_item.product.stock_quantity} items available")
        else:
            cart_item.quantity = quantity
            cart_item.save()
        
        cart_item.cart.calculate_subtotal()

    @staticmethod
    def remove_from_cart(cart, product_id, selected_color=None):
        """
        Remove item from cart.
        
        Args:
            cart: Cart instance
            product_id: Product UUID
            selected_color: Selected color (optional)
        """
        CartItem.objects.filter(
            cart=cart,
            product_id=product_id,
            selected_color=selected_color or ''
        ).delete()
        
        cart.calculate_subtotal()

    @staticmethod
    def merge_carts(from_cart, to_cart):
        """
        Merge anonymous cart to user cart after login.
        
        Args:
            from_cart: Anonymous cart (session-based)
            to_cart: User cart
        """
        for item in from_cart.items.all():
            CartService.add_to_cart(
                to_cart,
                item.product,
                item.quantity,
                item.selected_color
            )
        from_cart.delete()

    @staticmethod
    def get_cart_context(cart):
        """
        Get formatted context for cart display.
        
        Args:
            cart: Cart instance
        
        Returns:
            Dictionary with cart data
        """
        return {
            'cart': cart,
            'items': cart.items.select_related('product').all(),
            'item_count': cart.get_item_count(),
            'total_quantity': cart.get_total_quantity(),
            'subtotal': cart.subtotal,
            'discount_amount': cart.discount_amount,
        }


# ============================================================================
# COUPON & DISCOUNT SERVICES
# ============================================================================

class CouponService:
    """
    Service for managing coupons and discounts.
    """

    @staticmethod
    def validate_coupon(coupon_code, user=None, order_subtotal=Decimal('0')):
        """
        Validate coupon code and check conditions.
        
        Args:
            coupon_code: Coupon code string
            user: CustomUser instance (optional)
            order_subtotal: Order subtotal for minimum purchase check
        
        Returns:
            Coupon instance if valid, None otherwise
        """
        try:
            coupon = Coupon.objects.get(code=coupon_code.upper())
        except Coupon.DoesNotExist:
            return None
        
        # Check if valid
        if not coupon.is_valid():
            return None
        
        # Check minimum purchase
        if order_subtotal < coupon.min_purchase_amount:
            return None
        
        # Check usage limit per user
        if user and coupon.usage_per_user > 0:
            user_usage = Order.objects.filter(
                user=user,
                coupon_code=coupon_code.upper()
            ).count()
            if user_usage >= coupon.usage_per_user:
                return None
        
        return coupon

    @staticmethod
    def apply_coupon_to_cart(cart, coupon):
        """
        Apply coupon discount to cart.
        
        Args:
            cart: Cart instance
            coupon: Coupon instance
        
        Returns:
            Discount amount
        """
        discount = coupon.calculate_discount(cart.subtotal)
        cart.coupon_code = coupon.code
        cart.discount_amount = discount
        cart.save()
        return discount

    @staticmethod
    def remove_coupon_from_cart(cart):
        """
        Remove coupon from cart.
        
        Args:
            cart: Cart instance
        """
        cart.coupon_code = None
        cart.discount_amount = Decimal('0')
        cart.save()


# ============================================================================
# ORDER PROCESSING SERVICES
# ============================================================================

class OrderService:
    """
    Service for managing order creation and processing.
    """

    @staticmethod
    @transaction.atomic
    def create_order_from_cart(cart, shipping_address, shipping_method, user=None, guest_email=None):
        """
        Create order from cart.
        
        Args:
            cart: Cart instance
            shipping_address: ShippingAddress instance
            shipping_method: ShippingMethod instance
            user: CustomUser instance (optional)
            guest_email: Email for guest checkout (optional)
        
        Returns:
            Order instance
        """
        if cart.items.count() == 0:
            raise ValueError("Cart is empty")
        
        # Calculate totals
        subtotal = cart.subtotal
        shipping_cost = shipping_method.cost if shipping_method else Decimal('0')
        tax_rate = getattr(settings, 'TAX_RATE', Decimal('0.1'))
        
        order = Order(
            user=user,
            guest_email=guest_email,
            shipping_address=shipping_address,
            shipping_method=shipping_method,
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            coupon_code=cart.coupon_code,
            discount_amount=cart.discount_amount
        )
        
        # Calculate tax and total
        order.calculate_tax(float(tax_rate))
        order.calculate_total()
        order.save()
        
        # Create order items and update inventory
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.price_at_add,
                selected_color=cart_item.selected_color
            )
            
            # Reduce stock
            product = cart_item.product
            product.stock_quantity -= cart_item.quantity
            if product.stock_quantity < 0:
                product.stock_quantity = 0
            product.save(update_fields=['stock_quantity'])
        
        # Clear cart
        cart.clear()
        
        # Create initial status history
        OrderStatusHistory.objects.create(
            order=order,
            status='pending',
            notes='Order created'
        )
        
        return order

    @staticmethod
    def update_order_status(order, new_status, notes=None, created_by=None):
        """
        Update order status and create history.
        
        Args:
            order: Order instance
            new_status: New status value
            notes: Status change notes (optional)
            created_by: User making the change (optional)
        """
        if new_status == order.status:
            return
        
        old_status = order.status
        order.status = new_status
        
        # Update timestamps based on status
        if new_status == 'confirmed':
            order.mark_confirmed()
        elif new_status == 'shipped':
            order.mark_shipped()
        elif new_status == 'delivered':
            order.mark_delivered()
        else:
            order.save(update_fields=['status'])
        
        # Create history
        OrderStatusHistory.objects.create(
            order=order,
            status=new_status,
            notes=notes or f'Status changed from {old_status} to {new_status}',
            created_by=created_by
        )

    @staticmethod
    def cancel_order(order, reason=None):
        """
        Cancel order and restore inventory.
        
        Args:
            order: Order instance
            reason: Cancellation reason (optional)
        """
        if order.status in ['delivered', 'refunded', 'cancelled']:
            raise ValueError(f"Cannot cancel order with status: {order.status}")
        
        order.cancel()
        
        # Create status history
        OrderStatusHistory.objects.create(
            order=order,
            status='cancelled',
            notes=reason or 'Order cancelled'
        )


# ============================================================================
# PAYMENT SERVICES
# ============================================================================

class PaymentService:
    """
    Service for managing payments.
    In production, integrate with Stripe, PayPal, etc.
    """

    @staticmethod
    def create_payment(order, payment_method, amount=None):
        """
        Create payment record for order.
        
        Args:
            order: Order instance
            payment_method: Payment method choice
            amount: Payment amount (default: order total)
        
        Returns:
            Payment instance
        """
        if amount is None:
            amount = order.total_amount
        
        transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        
        payment = Payment.objects.create(
            transaction_id=transaction_id,
            order=order,
            amount=amount,
            payment_method=payment_method,
            status='pending'
        )
        
        return payment

    @staticmethod
    def process_payment(payment, card_data=None):
        """
        Process payment (integrate with payment gateway).
        
        Args:
            payment: Payment instance
            card_data: Card details dictionary (for testing)
        
        Returns:
            Success boolean
        """
        try:
            payment.status = 'processing'
            payment.save(update_fields=['status'])
            
            # In production: Call Stripe/PayPal API
            # For now, simulate successful payment
            payment.mark_completed()
            
            # Update order status
            OrderService.update_order_status(
                payment.order,
                'confirmed',
                'Payment processed successfully'
            )
            
            return True
        except Exception as e:
            logger.error(f"Payment processing error: {str(e)}")
            payment.status = 'failed'
            payment.save(update_fields=['status'])
            return False

    @staticmethod
    def refund_payment(payment, reason=None):
        """
        Process refund for payment.
        
        Args:
            payment: Payment instance
            reason: Refund reason (optional)
        """
        if payment.status not in ['completed', 'processing']:
            raise ValueError(f"Cannot refund payment with status: {payment.status}")
        
        # In production: Call refund API
        payment.status = 'refunded'
        payment.save(update_fields=['status'])


# ============================================================================
# EMAIL NOTIFICATION SERVICES
# ============================================================================

class EmailService:
    """
    Service for sending email notifications.
    """

    @staticmethod
    def send_order_confirmation(order):
        """
        Send order confirmation email to customer.
        
        Args:
            order: Order instance
        """
        try:
            recipient_email = order.user.email if order.user else order.guest_email
            
            context = {
                'order': order,
                'customer_name': order.shipping_address.full_name,
                'items': order.items.all(),
            }
            
            html_message = render_to_string('emails/order_confirmation.html', context)
            plain_message = strip_tags(html_message)
            
            send_mail(
                subject=f'Order Confirmation - {order.order_number}',
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient_email],
                html_message=html_message,
                fail_silently=False
            )
            
            logger.info(f"Order confirmation sent for {order.order_number}")
        except Exception as e:
            logger.error(f"Failed to send order confirmation: {str(e)}")

    @staticmethod
    def send_order_status_update(order, new_status):
        """
        Send order status update email.
        
        Args:
            order: Order instance
            new_status: New order status
        """
        try:
            recipient_email = order.user.email if order.user else order.guest_email
            
            status_messages = {
                'confirmed': 'Your order has been confirmed and will be processed soon.',
                'processing': 'Your order is being packed and prepared for shipment.',
                'shipped': f'Your order has been shipped! Tracking: {order.tracking_number}',
                'delivered': 'Your order has been delivered. Thank you for your purchase!',
                'cancelled': 'Your order has been cancelled.'
            }
            
            context = {
                'order': order,
                'status_message': status_messages.get(new_status, ''),
            }
            
            html_message = render_to_string('emails/order_status_update.html', context)
            plain_message = strip_tags(html_message)
            
            send_mail(
                subject=f'Order Status Update - {order.order_number}',
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient_email],
                html_message=html_message,
                fail_silently=False
            )
            
            logger.info(f"Status update email sent for {order.order_number}")
        except Exception as e:
            logger.error(f"Failed to send status update email: {str(e)}")

    @staticmethod
    def send_review_approval_notification(review):
        """
        Send email notifying user their review was approved.
        
        Args:
            review: Review instance
        """
        try:
            if not review.user or not review.user.email:
                return
            
            context = {
                'reviewer_name': review.user.get_full_name() or review.user.username,
                'product_name': review.product.name,
            }
            
            html_message = render_to_string('emails/review_approved.html', context)
            plain_message = strip_tags(html_message)
            
            send_mail(
                subject='Your Review Has Been Approved',
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[review.user.email],
                html_message=html_message,
                fail_silently=False
            )
        except Exception as e:
            logger.error(f"Failed to send review notification: {str(e)}")


# ============================================================================
# INVENTORY MANAGEMENT SERVICES
# ============================================================================

class InventoryService:
    """
    Service for managing product inventory.
    """

    @staticmethod
    def check_stock_availability(product, quantity):
        """
        Check if product has sufficient stock.
        
        Args:
            product: Product instance
            quantity: Required quantity
        
        Returns:
            Boolean
        """
        return product.stock_quantity >= quantity

    @staticmethod
    def reduce_stock(product, quantity):
        """
        Reduce product stock (after order confirmation).
        
        Args:
            product: Product instance
            quantity: Quantity to reduce
        """
        if not InventoryService.check_stock_availability(product, quantity):
            raise ValueError(f"Insufficient stock for {product.name}")
        
        product.stock_quantity -= quantity
        product.is_in_stock = product.stock_quantity > 0
        product.save(update_fields=['stock_quantity', 'is_in_stock'])

    @staticmethod
    def increase_stock(product, quantity, reason=''):
        """
        Increase product stock (order cancelled, refund, etc).
        
        Args:
            product: Product instance
            quantity: Quantity to add
            reason: Reason for increase
        """
        product.stock_quantity += quantity
        product.is_in_stock = product.stock_quantity > 0
        product.save(update_fields=['stock_quantity', 'is_in_stock'])

    @staticmethod
    def get_low_stock_products(threshold=10):
        """
        Get products with stock below threshold.
        
        Args:
            threshold: Stock level threshold
        
        Returns:
            QuerySet of low stock products
        """
        return Product.objects.filter(
            stock_quantity__lt=threshold,
            is_active=True
        ).order_by('stock_quantity')


# ============================================================================
# SEARCH & FILTER SERVICES
# ============================================================================

class ProductService:
    """
    Service for product-related operations.
    """

    @staticmethod
    def search_products(query):
        """
        Search products by name, description, or SKU.
        
        Args:
            query: Search query string
        
        Returns:
            QuerySet of matching products
        """
        from django.db.models import Q
        
        return Product.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(sku__icontains=query),
            is_active=True
        )

    @staticmethod
    def filter_products(
        category=None,
        brand=None,
        min_price=None,
        max_price=None,
        min_rating=None,
        sort_by='newest'
    ):
        """
        Filter products based on multiple criteria.
        
        Args:
            category: Category UUID or slug
            brand: Brand UUID or slug
            min_price: Minimum price
            max_price: Maximum price
            min_rating: Minimum average rating
            sort_by: Sort order (newest, price_low, price_high, rating, bestseller)
        
        Returns:
            QuerySet of filtered products
        """
        from django.db.models import Q
        
        queryset = Product.objects.filter(is_active=True)
        
        # Category filter
        if category:
            queryset = queryset.filter(category__id=category)
        
        # Brand filter
        if brand:
            queryset = queryset.filter(brand__id=brand)
        
        # Price range filter
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        # Rating filter
        if min_rating:
            queryset = queryset.filter(average_rating__gte=min_rating)
        
        # Sorting
        sort_map = {
            'newest': '-created_at',
            'price_low': 'price',
            'price_high': '-price',
            'rating': '-average_rating',
            'bestseller': '-is_bestseller',
        }
        order_by = sort_map.get(sort_by, '-created_at')
        queryset = queryset.order_by(order_by)
        
        return queryset

    @staticmethod
    def get_related_products(product, limit=5):
        """
        Get related products from same category.
        
        Args:
            product: Product instance
            limit: Maximum number of products
        
        Returns:
            QuerySet of related products
        """
        return Product.objects.filter(
            category=product.category,
            is_active=True
        ).exclude(id=product.id)[:limit]
