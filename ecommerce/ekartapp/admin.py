"""
Django admin configuration for the e-commerce application.

Customizes the Django admin interface for:
- User management
- Product catalog management
- Order management
- Payment processing
- Coupon management
- Contact messages
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.db.models import Sum, Avg, Count
from .models import (
    CustomUser, UserProfile, Category, Brand, Product,
    ProductImage, ProductSpecification, Review, Wishlist,
    WishlistItem, Cart, CartItem, Order, OrderItem,
    OrderStatusHistory, ShippingAddress, ShippingMethod,
    Payment, Coupon, ContactMessage, FAQ
)


# ============================================================================
# USER MANAGEMENT
# ============================================================================

class UserProfileInline(admin.TabularInline):
    """Inline admin for UserProfile."""
    model = UserProfile
    extra = 0
    fields = ('bio', 'gender', 'newsletter_subscribed', 'language')


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    """Custom admin for CustomUser model."""
    list_display = ('email', 'get_full_name', 'phone_number', 'is_verified_email', 'created_at')
    list_filter = ('is_verified_email', 'created_at')
    search_fields = ('email', 'first_name', 'last_name', 'phone_number')
    fieldsets = (
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone_number')}),
        ('Verification', {'fields': ('is_verified_email', 'is_verified_phone')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    inlines = [UserProfileInline]
    ordering = ('-created_at',)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin for UserProfile model."""
    list_display = ('user', 'gender', 'newsletter_subscribed', 'language')
    list_filter = ('gender', 'newsletter_subscribed', 'language')
    search_fields = ('user__email', 'user__first_name', 'user__last_name')
    readonly_fields = ('created_at', 'updated_at')


# ============================================================================
# PRODUCT MANAGEMENT
# ============================================================================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin for Category model."""
    list_display = ('name', 'slug', 'is_active', 'get_product_count', 'display_order')
    list_filter = ('is_active', 'created_at')
    list_editable = ('is_active', 'display_order')
    search_fields = ('name', 'slug', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    """Admin for Brand model."""
    list_display = ('name', 'slug', 'is_active')
    list_filter = ('is_active', 'created_at')
    list_editable = ('is_active',)
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')


class ProductImageInline(admin.TabularInline):
    """Inline admin for ProductImage."""
    model = ProductImage
    extra = 1
    fields = ('image', 'alt_text', 'is_primary', 'display_order')


class ProductSpecificationInline(admin.TabularInline):
    """Inline admin for ProductSpecification."""
    model = ProductSpecification
    extra = 1
    fields = ('key', 'value', 'display_order')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin for Product model."""
    list_display = (
        'name', 'sku', 'price', 'get_original_price',
        'category', 'brand', 'stock_status', 'is_featured',
        'is_bestseller', 'is_active', 'average_rating', 'created_at'
    )
    list_filter = (
        'is_active', 'is_featured', 'is_bestseller',
        'is_in_stock', 'category', 'brand',
        'created_at'
    )
    list_editable = ('is_featured', 'is_bestseller', 'is_active')
    search_fields = ('name', 'sku', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at', 'average_rating', 'total_reviews')
    
    fieldsets = (
        ('Product Information', {
            'fields': ('name', 'slug', 'description', 'short_description')
        }),
        ('Pricing & Inventory', {
            'fields': ('sku', 'price', 'original_price', 'discount_percentage',
                      'stock_quantity', 'is_in_stock')
        }),
        ('Categorization', {
            'fields': ('category', 'brand', 'colors')
        }),
        ('Ratings & Reviews', {
            'fields': ('average_rating', 'total_reviews'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active', 'is_featured', 'is_bestseller')
        }),
        ('SEO', {
            'fields': ('seo_title', 'seo_description', 'seo_keywords'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [ProductImageInline, ProductSpecificationInline]
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    
    def stock_status(self, obj):
        """Display stock status with color."""
        if obj.is_in_stock:
            return format_html(
                '<span style="color: green;">✓ In Stock</span>'
            )
        return format_html(
            '<span style="color: red;">✗ Out of Stock</span>'
        )
    stock_status.short_description = 'Stock Status'
    
    def get_original_price(self, obj):
        """Display original price with discount."""
        if obj.original_price:
            discount = obj.discount_percentage
            return format_html(
                '${} <span style="color: red;">-{}%</span>',
                obj.original_price, int(discount)
            )
        return '—'
    get_original_price.short_description = 'Original Price'


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    """Admin for ProductImage model."""
    list_display = ('get_product_name', 'get_image_preview', 'is_primary', 'display_order')
    list_filter = ('is_primary', 'product__category')
    search_fields = ('product__name', 'alt_text')
    list_editable = ('is_primary', 'display_order')
    readonly_fields = ('created_at',)
    
    def get_product_name(self, obj):
        return obj.product.name
    get_product_name.short_description = 'Product'
    
    def get_image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 50px;"/>',
                obj.image.url
            )
        return '—'
    get_image_preview.short_description = 'Image'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin for Review model."""
    list_display = ('user', 'get_product_name', 'rating', 'is_approved', 'is_verified_purchase', 'created_at')
    list_filter = ('is_approved', 'is_verified_purchase', 'rating', 'created_at')
    list_editable = ('is_approved',)
    search_fields = ('product__name', 'user__email', 'title', 'content')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Review Information', {
            'fields': ('product', 'user', 'title', 'content', 'rating')
        }),
        ('Status', {
            'fields': ('is_approved', 'is_verified_purchase')
        }),
        ('Metrics', {
            'fields': ('helpful_count', 'unhelpful_count'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_product_name(self, obj):
        return obj.product.name
    get_product_name.short_description = 'Product'


# ============================================================================
# CART & ORDER MANAGEMENT
# ============================================================================

class CartItemInline(admin.TabularInline):
    """Inline admin for CartItem."""
    model = CartItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price_at_add', 'created_at')
    can_delete = False


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """Admin for Cart model."""
    list_display = ('get_user_or_session', 'get_item_count', 'subtotal', 'discount_amount', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('user__email', 'session_key')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [CartItemInline]
    
    def get_user_or_session(self, obj):
        return obj.user.email if obj.user else f"Session: {obj.session_key[:10]}..."
    get_user_or_session.short_description = 'User/Session'


class OrderItemInline(admin.TabularInline):
    """Inline admin for OrderItem."""
    model = OrderItem
    extra = 0
    fields = ('product', 'quantity', 'price', 'selected_color')
    readonly_fields = ('product', 'quantity', 'price', 'selected_color')
    can_delete = False


class OrderStatusHistoryInline(admin.TabularInline):
    """Inline admin for OrderStatusHistory."""
    model = OrderStatusHistory
    extra = 0
    fields = ('status', 'notes', 'created_by', 'created_at')
    readonly_fields = ('status', 'notes', 'created_by', 'created_at')
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin for Order model."""
    list_display = (
        'order_number', 'get_customer', 'get_status_badge',
        'total_amount', 'get_item_count', 'created_at'
    )
    list_filter = ('status', 'created_at', 'shipping_method__name')
    search_fields = ('order_number', 'user__email', 'guest_email', 'shipping_address__full_name')
    readonly_fields = ('order_number', 'created_at', 'confirmed_at', 'shipped_at', 'delivered_at', 'updated_at')
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'user', 'guest_email', 'status')
        }),
        ('Shipping', {
            'fields': ('shipping_address', 'shipping_method', 'tracking_number', 'estimated_delivery')
        }),
        ('Pricing', {
            'fields': ('subtotal', 'shipping_cost', 'tax_amount', 'discount_amount', 'total_amount')
        }),
        ('Coupon', {
            'fields': ('coupon_code',),
            'classes': ('collapse',)
        }),
        ('Notes', {
            'fields': ('notes', 'customer_notes'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'confirmed_at', 'shipped_at', 'delivered_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    actions = ['mark_confirmed', 'mark_shipped', 'mark_delivered', 'cancel_order']
    
    def get_customer(self, obj):
        return obj.user.email if obj.user else obj.guest_email
    get_customer.short_description = 'Customer'
    
    def get_status_badge(self, obj):
        colors = {
            'pending': '#FFA500',
            'confirmed': '#4B7FFF',
            'processing': '#FF8A3D',
            'shipped': '#00E5FF',
            'delivered': '#00E676',
            'cancelled': '#FF4B5A',
        }
        color = colors.get(obj.status, '#999')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            color, obj.get_status_display()
        )
    get_status_badge.short_description = 'Status'
    
    def get_item_count(self, obj):
        return obj.get_item_count()
    get_item_count.short_description = 'Items'
    
    def mark_confirmed(self, request, queryset):
        for order in queryset:
            order.mark_confirmed()
        self.message_user(request, f'Confirmed {queryset.count()} orders')
    mark_confirmed.short_description = 'Mark selected orders as confirmed'
    
    def mark_shipped(self, request, queryset):
        for order in queryset:
            order.mark_shipped()
        self.message_user(request, f'Shipped {queryset.count()} orders')
    mark_shipped.short_description = 'Mark selected orders as shipped'
    
    def mark_delivered(self, request, queryset):
        for order in queryset:
            order.mark_delivered()
        self.message_user(request, f'Delivered {queryset.count()} orders')
    mark_delivered.short_description = 'Mark selected orders as delivered'
    
    def cancel_order(self, request, queryset):
        for order in queryset:
            if order.status not in ['delivered', 'cancelled']:
                order.cancel()
        self.message_user(request, f'Cancelled {queryset.count()} orders')
    cancel_order.short_description = 'Cancel selected orders'


@admin.register(ShippingAddress)
class ShippingAddressAdmin(admin.ModelAdmin):
    """Admin for ShippingAddress model."""
    list_display = ('full_name', 'get_user_email', 'city', 'state', 'is_default')
    list_filter = ('country', 'is_default', 'created_at')
    search_fields = ('full_name', 'email', 'user__email')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('is_default',)
    
    def get_user_email(self, obj):
        return obj.user.email
    get_user_email.short_description = 'User'


@admin.register(ShippingMethod)
class ShippingMethodAdmin(admin.ModelAdmin):
    """Admin for ShippingMethod model."""
    list_display = ('name', 'cost', 'estimated_days', 'is_active', 'display_order')
    list_filter = ('is_active',)
    list_editable = ('is_active', 'display_order')
    fieldsets = (
        ('Shipping Method', {
            'fields': ('name', 'description')
        }),
        ('Cost & Time', {
            'fields': ('cost', 'estimated_days')
        }),
        ('Status', {
            'fields': ('is_active', 'display_order')
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Admin for Payment model."""
    list_display = ('transaction_id', 'get_order_number', 'amount', 'get_status_badge', 'payment_method', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('transaction_id', 'order__order_number', 'order__user__email')
    readonly_fields = ('transaction_id', 'created_at', 'processed_at', 'updated_at')
    
    fieldsets = (
        ('Payment Information', {
            'fields': ('transaction_id', 'order', 'amount', 'currency')
        }),
        ('Method & Status', {
            'fields': ('payment_method', 'status')
        }),
        ('Card Details', {
            'fields': ('card_last_four', 'card_brand'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'processed_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_order_number(self, obj):
        return obj.order.order_number
    get_order_number.short_description = 'Order'
    
    def get_status_badge(self, obj):
        colors = {
            'pending': '#FFA500',
            'processing': '#FF8A3D',
            'completed': '#00E676',
            'failed': '#FF4B5A',
            'refunded': '#4B7FFF',
        }
        color = colors.get(obj.status, '#999')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            color, obj.get_status_display()
        )
    get_status_badge.short_description = 'Status'


# ============================================================================
# PROMOTIONAL & CONTACT
# ============================================================================

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    """Admin for Coupon model."""
    list_display = ('code', 'get_discount_display', 'is_active', 'valid_from', 'valid_to')
    list_filter = ('is_active', 'discount_type', 'valid_from', 'valid_to')
    list_editable = ('is_active',)
    search_fields = ('code', 'description')
    readonly_fields = ('created_at', 'updated_at', 'current_usage')
    
    fieldsets = (
        ('Coupon Information', {
            'fields': ('code', 'description', 'is_active', 'is_public')
        }),
        ('Discount', {
            'fields': ('discount_type', 'discount_value', 'min_purchase_amount', 'max_discount_amount')
        }),
        ('Usage', {
            'fields': ('usage_limit', 'usage_per_user', 'current_usage')
        }),
        ('Validity', {
            'fields': ('valid_from', 'valid_to')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_discount_display(self, obj):
        symbol = '%' if obj.discount_type == 'percentage' else '$'
        return f'{obj.discount_value}{symbol}'
    get_discount_display.short_description = 'Discount'


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    """Admin for ContactMessage model."""
    list_display = ('subject', 'email', 'is_read', 'is_resolved', 'created_at')
    list_filter = ('is_read', 'is_resolved', 'created_at')
    list_editable = ('is_read', 'is_resolved')
    search_fields = ('subject', 'email', 'message')
    readonly_fields = ('created_at',)
    
    fieldsets = (
        ('Message Information', {
            'fields': ('name', 'email', 'subject', 'message', 'user')
        }),
        ('Status', {
            'fields': ('is_read', 'is_resolved')
        }),
        ('Response', {
            'fields': ('response',),
            'classes': ('collapse',)
        }),
        ('Timestamp', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    """Admin for FAQ model."""
    list_display = ('question', 'category', 'is_active', 'display_order')
    list_filter = ('category', 'is_active')
    list_editable = ('is_active', 'display_order')
    search_fields = ('question', 'answer', 'category')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('FAQ Content', {
            'fields': ('question', 'answer')
        }),
        ('Categorization', {
            'fields': ('category', 'display_order')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# ============================================================================
# ADMIN SITE CUSTOMIZATION
# ============================================================================

admin.site.site_header = 'Nitec Audio Store Admin'
admin.site.site_title = 'Nitec Admin'
admin.site.index_title = 'Welcome to Nitec Audio Store Administration'
