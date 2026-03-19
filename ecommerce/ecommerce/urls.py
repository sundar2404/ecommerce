"""
URL routing configuration for the e-commerce application.

URL patterns are organized by functionality:
- Product catalog (home, products, product detail)
- Shopping cart
- Checkout and payment
- User authentication and account
- Wishlist
- Contact and pages
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Include app URLs
    path('', include('ekartapp.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
