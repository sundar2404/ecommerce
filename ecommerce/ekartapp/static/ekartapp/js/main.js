/* ============================================================================
   MAIN UTILITY FUNCTIONS
   ============================================================================ */

// Add animation for fade out
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeOut {
        from { opacity: 1; transform: translateY(0); }
        to { opacity: 0; transform: translateY(-10px); }
    }
    
    .highlight {
        animation: pulse 0.5s ease !important;
    }
`;
document.head.appendChild(style);

/* ============================================================================
   FORMAT CURRENCY
   ============================================================================ */

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

/* ============================================================================
   FORM VALIDATION
   ============================================================================ */

class FormValidator {
    constructor(formElement) {
        this.form = formElement;
        this.fields = {};
        this.init();
    }
    
    init() {
        this.form.querySelectorAll('input, textarea, select').forEach(field => {
            field.addEventListener('blur', () => this.validateField(field));
            field.addEventListener('change', () => this.validateField(field));
        });
        
        this.form.addEventListener('submit', (e) => {
            if (!this.validateForm()) {
                e.preventDefault();
            }
        });
    }
    
    validateField(field) {
        const value = field.value.trim();
        const type = field.type;
        const name = field.name;
        let isValid = true;
        
        // Remove previous error
        const errorElement = field.parentElement.querySelector('.error-message');
        if (errorElement) errorElement.remove();
        field.classList.remove('is-invalid');
        
        // Validate based on type
        if (type === 'email') {
            isValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
            if (!isValid) this.showError(field, 'Invalid email address');
        } else if (type === 'tel') {
            isValid = /^[\d\s\-\+\(\)]+$/.test(value) && value.length >= 10;
            if (!isValid) this.showError(field, 'Invalid phone number');
        } else if (type === 'password') {
            isValid = value.length >= 8;
            if (!isValid) this.showError(field, 'Password must be at least 8 characters');
        } else if (field.required) {
            isValid = value.length > 0;
            if (!isValid) this.showError(field, 'This field is required');
        }
        
        this.fields[name] = isValid;
        return isValid;
    }
    
    validateForm() {
        let isFormValid = true;
        this.form.querySelectorAll('input, textarea, select').forEach(field => {
            if (field.required && !this.validateField(field)) {
                isFormValid = false;
            }
        });
        return isFormValid;
    }
    
    showError(field, message) {
        field.classList.add('is-invalid');
        const errorEl = document.createElement('small');
        errorEl.className = 'error-message text-danger d-block mt-1';
        errorEl.textContent = message;
        field.parentElement.appendChild(errorEl);
    }
}

/* ============================================================================
   INITIALIZE FORM VALIDATION
   ============================================================================ */

document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('form').forEach(form => {
        if (!form.id?.includes('filter')) { // Skip filter forms
            new FormValidator(form);
        }
    });
});

/* ============================================================================
   DEBOUNCE FUNCTION
   ============================================================================ */

function debounce(func, delay) {
    let timeoutId;
    return function(...args) {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => func(...args), delay);
    };
}

/* ============================================================================
   COPY TO CLIPBOARD
   ============================================================================ */

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showNotification('Copied to clipboard!', 'success');
    }).catch(() => {
        showNotification('Failed to copy', 'danger');
    });
}

/* ============================================================================
   SMOOTH SCROLL
   ============================================================================ */

document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

/* ============================================================================
   RESPONSIVE TABLE WRAPPER
   ============================================================================ */

document.addEventListener('DOMContentLoaded', function() {
    const tables = document.querySelectorAll('table');
    tables.forEach(table => {
        if (window.innerWidth < 768) {
            table.classList.add('table-responsive');
            const wrapper = document.createElement('div');
            wrapper.className = 'table-responsive';
            table.parentElement.insertBefore(wrapper, table);
            wrapper.appendChild(table);
        }
    });
});

/* ============================================================================
   HANDLE DYNAMIC CONTENT
   ============================================================================ */

// Re-initialize components when content is dynamically added
function reinitializeComponents() {
    // Re-initialize cart buttons
    document.querySelectorAll('.add-to-cart-btn').forEach(btn => {
        if (!btn._initialized) {
            btn.addEventListener('click', function() {
                const productId = this.dataset.productId;
                const quantity = document.getElementById('qty-input')?.value || 1;
                const color = document.getElementById('color-select')?.value || '';
                addToCart(productId, quantity, color);
            });
            btn._initialized = true;
        }
    });
    
    // Re-initialize wishlist buttons
    document.querySelectorAll('.wishlist-btn').forEach(btn => {
        if (!btn._initialized) {
            btn.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                const productId = this.dataset.productId;
                toggleWishlist(productId);
            });
            btn._initialized = true;
        }
    });
}

document.addEventListener('DOMContentLoaded', reinitializeComponents);

/* ============================================================================
   ACCESSIBILITY IMPROVEMENTS
   ============================================================================ */

// Add keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + K to focus search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.querySelector('input[placeholder*="Search"]');
        if (searchInput) searchInput.focus();
    }
    
    // Escape to close modals
    if (e.key === 'Escape') {
        const openModals = document.querySelectorAll('.modal.show');
        openModals.forEach(modal => {
            const bsModal = bootstrap.Modal.getInstance(modal);
            if (bsModal) bsModal.hide();
        });
    }
});

/* ============================================================================
   DYNAMIC PAGE TITLE UPDATE
   ============================================================================ */

function updatePageTitle(newTitle) {
    document.title = newTitle + ' - Nitec Audio Store';
}

/* ============================================================================
   LOGGING & DEBUGGING (Development only)
   ============================================================================ */

if (window.DEBUG) {
    console.log('Nitec Audio Store - Frontend loaded');
    console.log('Available functions:');
    console.log('- addToCart(productId, quantity, color)');
    console.log('- toggleWishlist(productId)');
    console.log('- updateCart(itemId, quantity)');
    console.log('- removeFromCart(itemId)');
    console.log('- applyCoupon(code)');
}
