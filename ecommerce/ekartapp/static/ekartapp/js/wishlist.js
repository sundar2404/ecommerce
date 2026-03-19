/* ============================================================================
   WISHLIST MANAGEMENT - AJAX FUNCTIONALITY
   ============================================================================ */

function toggleWishlist(productId) {
    const btn = document.querySelector(`[data-product-id="${productId}"].wishlist-btn`);
    const isInWishlist = btn.dataset.inWishlist === 'true';
    
    // build URL reliably (use origin in case app is mounted)
    const base = window.location.origin || '';
    const urlPath = isInWishlist ? `/wishlist/remove/${productId}/` : `/wishlist/add/${productId}/`;
    const url = base + urlPath;

    // CSRF: prefer global `csrfToken`, else try cookie fallback
    function getCookie(name) {
        const v = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
        return v ? v.pop() : '';
    }
    const token = (typeof csrfToken !== 'undefined' && csrfToken) ? csrfToken : getCookie('csrftoken');

    $.ajax({
        url: url,
        type: 'POST',
        headers: {
            'X-CSRFToken': token,
            'X-Requested-With': 'XMLHttpRequest'
        },
        data: {},
        success: function(response) {
            console.debug('Wishlist response', response);
            if (response && response.success) {
                // Toggle button state
                btn.dataset.inWishlist = response.in_wishlist ? 'true' : 'false';

                // Update icon (use FontAwesome regular vs solid)
                const icon = btn.querySelector('i');
                if (response.in_wishlist) {
                    if (icon) { icon.classList.remove('far'); icon.classList.add('fas'); }
                    btn.classList.add('active');
                    const textSpan = btn.querySelector('.wishlist-text');
                    if (textSpan) textSpan.textContent = 'Remove from Wishlist';
                    showNotification(response.message || 'Added to wishlist!', 'success');
                } else {
                    if (icon) { icon.classList.remove('fas'); icon.classList.add('far'); }
                    btn.classList.remove('active');
                    const textSpan = btn.querySelector('.wishlist-text');
                    if (textSpan) textSpan.textContent = 'Add to Wishlist';
                    showNotification(response.message || 'Removed from wishlist', 'info');
                }

                // update header badge if provided
                if (response.wishlist_count !== undefined) {
                    const badge = document.getElementById('wishlist-badge');
                    if (badge) badge.textContent = response.wishlist_count;
                }
            }
        },
        error: function(xhr) {
            console.error('Wishlist AJAX error', xhr);
            if (xhr.status === 302 || xhr.status === 401 || xhr.status === 403) {
                showNotification('Please login to use the wishlist', 'warning');
                setTimeout(() => { window.location.href = `/accounts/login/?next=${window.location.pathname}`; }, 800);
                return;
            }
            const data = (xhr && xhr.responseJSON) ? xhr.responseJSON : {};
            showNotification(data.message || data.error || 'Error updating wishlist', 'danger');
        }
    });
}

/* ============================================================================
   WISHLIST BUTTON HANDLERS
   ============================================================================ */

document.addEventListener('DOMContentLoaded', function() {
    // Wishlist buttons
    document.querySelectorAll('.wishlist-btn').forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            const productId = this.dataset.productId;
            toggleWishlist(productId);
        });
    });
});
