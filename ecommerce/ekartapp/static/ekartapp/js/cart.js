/* ============================================================================
   CART MANAGEMENT - AJAX FUNCTIONALITY
   ============================================================================ */

function addToCart(productId, quantity = 1, selectedColor = '') {
    const data = {
        quantity: parseInt(quantity) || 1,
        selected_color: selectedColor
    };

    $.ajax({
        url: `/cart/add/${productId}/`,
        type: 'POST',
        contentType: 'application/json',
        headers: {
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest'
        },
        data: JSON.stringify(data),
        success: function(response) {
            if (response.success) {
                // Update cart count badge
                updateCartBadge(response.cart_count);
                
                // Show success message
                showNotification('Product added to cart!', 'success');
                
                // Scroll to cart button
                const cartBtn = document.querySelector('[href*="cart"]');
                if (cartBtn) {
                    cartBtn.classList.add('highlight');
                    setTimeout(() => cartBtn.classList.remove('highlight'), 500);
                }
            }
        },
        error: function(response) {
            const data = response.responseJSON;
            showNotification(data.error || 'Error adding to cart', 'danger');
        }
    });
}

function updateCart(itemId, quantity) {
    const data = { quantity: parseInt(quantity) };

    $.ajax({
        url: `/cart/update/${itemId}/`,
        type: 'POST',
        contentType: 'application/json',
        headers: {
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest'
        },
        data: JSON.stringify(data),
        success: function(response) {
            if (response.success) {
                // Update cart totals
                updateCartTotals(response);
                showNotification('Cart updated', 'success');
            }
        },
        error: function(response) {
            const data = response.responseJSON;
            showNotification(data.error || 'Error updating cart', 'danger');
        }
    });
}

function removeFromCart(itemId) {
    if (!confirm('Remove this item from cart?')) {
        return;
    }

    $.ajax({
        url: `/cart/remove/${itemId}/`,
        type: 'POST',
        contentType: 'application/json',
        headers: {
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest'
        },
        data: JSON.stringify({}),
        success: function(response) {
            if (response.success) {
                // Remove item from DOM
                const itemElement = document.querySelector(`[data-item-id="${itemId}"]`);
                if (itemElement) {
                    itemElement.style.animation = 'fadeOut 0.3s ease';
                    setTimeout(() => itemElement.remove(), 300);
                }
                
                // Update cart count
                updateCartBadge(response.cart_count);
                
                // Update totals
                updateCartTotals(response);
                
                showNotification('Item removed from cart', 'info');
                
                // Reload page if cart is empty
                if (response.cart_count === 0) {
                    setTimeout(() => location.reload(), 1000);
                }
            }
        },
        error: function(response) {
            const data = response.responseJSON;
            showNotification(data.error || 'Error removing item', 'danger');
        }
    });
}

function applyCoupon(couponCode) {
    const data = { coupon_code: couponCode };

    $.ajax({
        url: `/cart/coupon/`,
        type: 'POST',
        contentType: 'application/json',
        headers: {
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest'
        },
        data: JSON.stringify(data),
        success: function(response) {
            if (response.success) {
                // Update cart totals with discount
                updateCartTotals(response);
                showNotification(`Coupon applied! You save $${response.discount.toFixed(2)}`, 'success');
            }
        },
        error: function(response) {
            const data = response.responseJSON;
            showNotification(data.error || 'Invalid coupon code', 'danger');
        }
    });
}

function updateCartBadge(count) {
    const badge = document.getElementById('cart-badge');
    if (badge) {
        badge.textContent = count;
        badge.style.animation = 'none';
        setTimeout(() => {
            badge.style.animation = 'pulse 0.5s ease';
        }, 10);
    }
}

function updateCartTotals(response) {
    // Update subtotal
    const subtotal = document.getElementById('subtotal');
    if (subtotal) subtotal.textContent = `$${response.subtotal.toFixed(2)}`;
    
    // Update shipping
    const shipping = document.getElementById('shipping');
    if (shipping) shipping.textContent = `$${response.shipping.toFixed(2)}`;
    
    // Update tax
    const tax = document.getElementById('tax');
    if (tax) tax.textContent = `$${response.tax.toFixed(2)}`;
    
    // Update discount
    const discount = document.getElementById('discount');
    if (discount) {
        if (response.discount > 0) {
            discount.textContent = `-$${response.discount.toFixed(2)}`;
            discount.parentElement.style.display = 'flex';
        } else {
            discount.parentElement.style.display = 'none';
        }
    }
    
    // Update total
    const total = document.getElementById('total');
    if (total) total.textContent = `$${response.total.toFixed(2)}`;
}

/* ============================================================================
   NOTIFICATION SYSTEM
   ============================================================================ */

function showNotification(message, type = 'info') {
    const alertClass = `alert-${type}`;
    const iconMap = {
        'success': 'fas fa-check-circle',
        'danger': 'fas fa-exclamation-circle',
        'warning': 'fas fa-exclamation-triangle',
        'info': 'fas fa-info-circle'
    };
    
    const html = `
        <div class="alert ${alertClass} alert-dismissible fade show" role="alert">
            <i class="${iconMap[type]}"></i> ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
    `;
    
    // Create alert container if it doesn't exist
    let container = document.querySelector('.notification-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'notification-container fixed-top mt-3';
        container.style.zIndex = '9999';
        container.style.maxWidth = '500px';
        container.style.right = '20px';
        document.body.appendChild(container);
    }
    
    container.insertAdjacentHTML('beforeend', html);
    
    // Auto-dismiss after 5 seconds
    const alert = container.lastElementChild;
    setTimeout(() => {
        alert.classList.remove('show');
        setTimeout(() => alert.remove(), 300);
    }, 5000);
}

/* ============================================================================
   ADD TO CART BUTTON HANDLERS
   ============================================================================ */

document.addEventListener('DOMContentLoaded', function() {
    // Add to cart buttons
    document.querySelectorAll('.add-to-cart-btn').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const productId = this.dataset.productId;
            const quantity = document.getElementById('qty-input')?.value || 1;
            const color = document.getElementById('color-select')?.value || '';
            addToCart(productId, quantity, color);
        });
    });
});
