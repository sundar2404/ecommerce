"""
Django signals for the e-commerce application.

Handles automatic tasks such as:
- Updating product average rating when reviews are added/modified
- Sending email notifications when orders are created/updated
- Restoring inventory when orders are cancelled
- Creating user profiles when new users are registered
- Cleaning up old anonymous carts
"""

from django.db.models.signals import post_save, post_delete, pre_delete
from django.dispatch import receiver
from django.db.models import Avg, Count
from django.utils import timezone
from datetime import timedelta
import logging

from .models import (
    Review, Product, Order, OrderStatusHistory, CustomUser,
    UserProfile, Cart, CartItem
)
from .services import EmailService, InventoryService

logger = logging.getLogger(__name__)


# ============================================================================
# USER SIGNALS
# ============================================================================

@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Create a UserProfile when a new CustomUser is created.
    
    Signal fires after a CustomUser instance is saved.
    If it's a new user (created=True), creates an associated UserProfile.
    """
    if created:
        try:
            UserProfile.objects.create(user=instance)
            logger.info(f"UserProfile created for user {instance.email}")
        except Exception as e:
            logger.error(f"Error creating UserProfile for user {instance.email}: {str(e)}")


@receiver(post_save, sender=CustomUser)
def save_user_profile(sender, instance, **kwargs):
    """
    Save the UserProfile when the CustomUser is saved.
    
    Ensures UserProfile is always saved when CustomUser is updated.
    """
    if hasattr(instance, 'userprofile'):
        try:
            instance.userprofile.save()
        except Exception as e:
            logger.error(f"Error saving UserProfile for user {instance.email}: {str(e)}")


# ============================================================================
# REVIEW SIGNALS
# ============================================================================

@receiver(post_save, sender=Review)
def update_product_rating_on_review_save(sender, instance, created, **kwargs):
    """
    Update product's average rating when a review is saved or approved.
    
    Recalculates average rating and total review count for the product.
    Only includes approved reviews in the calculation.
    """
    try:
        product = instance.product
        
        # Calculate average rating from approved reviews
        approved_reviews = product.review_set.filter(is_approved=True)
        
        if approved_reviews.exists():
            avg_rating = approved_reviews.aggregate(avg=Avg('rating'))['avg']
            total_reviews = approved_reviews.count()
            
            product.average_rating = round(avg_rating, 1) if avg_rating else 0
            product.total_reviews = total_reviews
            product.save(update_fields=['average_rating', 'total_reviews'])
            
            logger.info(f"Updated rating for product {product.id}: {product.average_rating} ({total_reviews} reviews)")
        else:
            product.average_rating = 0
            product.total_reviews = 0
            product.save(update_fields=['average_rating', 'total_reviews'])
            
    except Exception as e:
        logger.error(f"Error updating product rating for review {instance.id}: {str(e)}")


@receiver(post_delete, sender=Review)
def update_product_rating_on_review_delete(sender, instance, **kwargs):
    """
    Update product's average rating when a review is deleted.
    
    Recalculates metrics after deletion.
    """
    try:
        product = instance.product
        
        # Recalculate with remaining reviews
        approved_reviews = product.review_set.filter(is_approved=True)
        
        if approved_reviews.exists():
            avg_rating = approved_reviews.aggregate(avg=Avg('rating'))['avg']
            total_reviews = approved_reviews.count()
            
            product.average_rating = round(avg_rating, 1) if avg_rating else 0
            product.total_reviews = total_reviews
        else:
            product.average_rating = 0
            product.total_reviews = 0
        
        product.save(update_fields=['average_rating', 'total_reviews'])
        
        logger.info(f"Updated rating for product {product.id} after review deletion: {product.average_rating}")
        
    except Exception as e:
        logger.error(f"Error updating product rating after review deletion: {str(e)}")


# ============================================================================
# ORDER SIGNALS
# ============================================================================

@receiver(post_save, sender=Order)
def send_order_notification(sender, instance, created, **kwargs):
    """
    Send email notification when an order is created or updated.
    
    Sends different emails based on order status:
    - Order confirmation for new orders
    - Status update notifications for status changes
    """
    try:
        email_service = EmailService()
        
        if created:
            # Send order confirmation email for new orders
            logger.info(f"Sending order confirmation for order {instance.order_number}")
            email_service.send_order_confirmation(instance)
        
        # For status updates, email is sent via signal on OrderStatusHistory
        
    except Exception as e:
        logger.error(f"Error sending order notification for order {instance.order_number}: {str(e)}")


@receiver(post_save, sender=OrderStatusHistory)
def send_status_update_notification(sender, instance, created, **kwargs):
    """
    Send email notification when order status is updated.
    
    Sends status-specific notifications (shipped, delivered, cancelled).
    """
    if created:
        try:
            order = instance.order
            email_service = EmailService()
            
            status_map = {
                'confirmed': 'Order Confirmed',
                'processing': 'Order Processing',
                'shipped': 'Order Shipped',
                'delivered': 'Order Delivered',
                'cancelled': 'Order Cancelled',
            }
            
            # Send appropriate email based on status
            if instance.status in status_map:
                logger.info(f"Sending {instance.status} notification for order {order.order_number}")
                email_service.send_order_status_update(order, instance.status, instance.notes)
            
        except Exception as e:
            logger.error(f"Error sending status update notification: {str(e)}")


@receiver(pre_delete, sender=Order)
def restore_inventory_on_order_delete(sender, instance, **kwargs):
    """
    Restore product inventory when an order is deleted.
    
    Increases product stock by the quantity ordered for each item.
    Should typically be called via order.cancel() instead of direct deletion.
    """
    try:
        inventory_service = InventoryService()
        
        for order_item in instance.orderitem_set.all():
            inventory_service.increase_stock(
                product=order_item.product,
                quantity=order_item.quantity
            )
            logger.info(f"Restored {order_item.quantity} units for product {order_item.product.id}")
        
    except Exception as e:
        logger.error(f"Error restoring inventory for order {instance.order_number}: {str(e)}")


# ============================================================================
# CART SIGNALS
# ============================================================================

@receiver(post_save, sender=CartItem)
def update_cart_on_item_change(sender, instance, created, **kwargs):
    """
    Update cart totals when a CartItem is added or modified.
    
    Could be extended to trigger price recalculation or coupon re-validation.
    """
    try:
        cart = instance.cart
        # Cart totals are calculated in the Cart model via methods
        # This signal can be used for additional logic if needed
        logger.debug(f"CartItem updated for cart {cart.id}")
        
    except Exception as e:
        logger.error(f"Error updating cart after item change: {str(e)}")


@receiver(post_delete, sender=CartItem)
def update_cart_on_item_delete(sender, instance, **kwargs):
    """
    Handle cleanup when a CartItem is deleted.
    
    If cart becomes empty, could trigger additional actions.
    """
    try:
        cart = instance.cart
        
        # Check if cart is now empty
        if not cart.cartitem_set.exists():
            logger.info(f"Cart {cart.id} is now empty")
            # Could trigger actions like clearing coupon, etc.
        
    except Exception as e:
        logger.error(f"Error handling cart item deletion: {str(e)}")


# ============================================================================
# CLEANUP SIGNALS
# ============================================================================

def cleanup_old_anonymous_carts():
    """
    Clean up anonymous carts older than 30 days.
    
    Should be called periodically via a management command or Celery task.
    Removes session-based carts that are no longer active.
    """
    try:
        cutoff_date = timezone.now() - timedelta(days=30)
        
        # Delete old anonymous carts (user is null, created before cutoff)
        old_carts = Cart.objects.filter(
            user__isnull=True,
            created_at__lt=cutoff_date
        )
        count, _ = old_carts.delete()
        
        logger.info(f"Cleaned up {count} old anonymous carts")
        return count
        
    except Exception as e:
        logger.error(f"Error cleaning up old carts: {str(e)}")
        return 0


def cleanup_expired_coupons():
    """
    Mark expired coupons as inactive.
    
    Should be called periodically to maintain coupon data integrity.
    """
    try:
        from .models import Coupon
        from django.utils import timezone
        
        now = timezone.now()
        expired_count = Coupon.objects.filter(
            is_active=True,
            valid_to__lt=now
        ).update(is_active=False)
        
        logger.info(f"Deactivated {expired_count} expired coupons")
        return expired_count
        
    except Exception as e:
        logger.error(f"Error cleaning up expired coupons: {str(e)}")
        return 0


# ============================================================================
# SIGNAL REGISTRATION
# ============================================================================

# Signals are automatically connected when this module is imported
# in the AppConfig.ready() method (see apps.py)
