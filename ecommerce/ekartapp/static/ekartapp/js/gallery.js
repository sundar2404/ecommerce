/* ============================================================================
   PRODUCT IMAGE GALLERY
   ============================================================================ */

class ImageGallery {
    constructor(container) {
        this.container = container;
        this.mainImage = container.querySelector('#main-image');
        this.thumbnails = container.querySelectorAll('.thumbnail-img');
        this.init();
    }
    
    init() {
        if (!this.mainImage || this.thumbnails.length === 0) return;
        
        this.thumbnails.forEach(thumb => {
            thumb.addEventListener('click', () => this.selectImage(thumb));
        });
    }
    
    selectImage(thumbnail) {
        // Fade out main image
        this.mainImage.style.opacity = '0.5';
        
        // Update source
        setTimeout(() => {
            this.mainImage.src = thumbnail.src;
            this.mainImage.style.opacity = '1';
        }, 150);
        
        // Highlight selected thumbnail
        this.thumbnails.forEach(thumb => thumb.classList.remove('active'));
        thumbnail.classList.add('active');
    }
}

/* ============================================================================
   INITIALIZE ON DOM LOAD
   ============================================================================ */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize image galleries
    const galleries = document.querySelectorAll('.product-image-container');
    galleries.forEach(gallery => {
        new ImageGallery(gallery.parentElement);
    });
});

/* ============================================================================
   IMAGE LAZY LOADING
   ============================================================================ */

if ('IntersectionObserver' in window) {
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.removeAttribute('data-src');
                imageObserver.unobserve(img);
            }
        });
    });
    
    document.querySelectorAll('img[data-src]').forEach(img => {
        imageObserver.observe(img);
    });
}
