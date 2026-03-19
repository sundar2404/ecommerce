"""
Django forms for the e-commerce application.

This module contains all forms for:
- User authentication (login, registration, password reset)
- Product filtering and search
- Cart management
- Checkout and payment
- Reviews and ratings
- Contact and newsletter
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from .models import (
    CustomUser, UserProfile, Review, Cart, CartItem,
    ShippingAddress, Order, ContactMessage, Wishlist
)
import re


# ============================================================================
# AUTHENTICATION FORMS
# ============================================================================

class CustomUserCreationForm(UserCreationForm):
    """
    Extended user registration form with email and additional fields.
    Extends Django's UserCreationForm with custom validation.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email',
            'aria-label': 'Email'
        })
    )
    
    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First name',
            'aria-label': 'First name'
        })
    )
    
    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last name',
            'aria-label': 'Last name'
        })
    )
    
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a password',
            'aria-label': 'Password'
        })
    )
    
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password',
            'aria-label': 'Confirm password'
        })
    )
    
    agree_terms = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'aria-label': 'I agree to Terms & Conditions'
        }),
        label='I agree to Terms & Conditions'
    )

    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email', 'password1', 'password2', 'agree_terms')

    def clean_email(self):
        """Validate email is unique."""
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError('This email is already registered.')
        return email

    def clean_password2(self):
        """Validate passwords match."""
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError('Passwords do not match.')
        return password2

    def clean_first_name(self):
        """Validate first name."""
        first_name = self.cleaned_data.get('first_name')
        if not re.match(r'^[a-zA-Z\s]+$', first_name):
            raise ValidationError('First name should contain only letters.')
        return first_name

    def save(self, commit=True):
        """Save user and create profile."""
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']  # Use email as username
        if commit:
            user.save()
            # Create user profile
            UserProfile.objects.get_or_create(user=user)
        return user


class CustomAuthenticationForm(AuthenticationForm):
    """
    Extended login form with email support.
    Allows login with email instead of username.
    """
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email',
            'autocomplete': 'email',
            'aria-label': 'Email'
        })
    )
    
    password = forms.CharField(
        label='Password',
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password',
            'aria-label': 'Password'
        })
    )
    
    remember_me = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'aria-label': 'Remember me'
        }),
        label='Remember me'
    )

    def clean_username(self):
        """Allow login with email."""
        email = self.cleaned_data.get('username')
        try:
            user = CustomUser.objects.get(email=email)
            self.cleaned_data['username'] = user.username
        except CustomUser.DoesNotExist:
            raise ValidationError('No account found with this email.')
        return email


class PasswordResetRequestForm(forms.Form):
    """
    Form for requesting password reset.
    """
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'aria-label': 'Email'
        })
    )

    def clean_email(self):
        """Validate email exists."""
        email = self.cleaned_data.get('email')
        if not CustomUser.objects.filter(email=email).exists():
            raise ValidationError('No account found with this email.')
        return email


class PasswordResetForm(forms.Form):
    """
    Form for resetting password.
    """
    password1 = forms.CharField(
        label='New Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter new password',
            'aria-label': 'New password'
        })
    )
    
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm new password',
            'aria-label': 'Confirm password'
        })
    )

    def clean(self):
        """Validate passwords match."""
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError('Passwords do not match.')
        return cleaned_data


# ============================================================================
# PRODUCT FILTER & SEARCH FORMS
# ============================================================================

class ProductFilterForm(forms.Form):
    """
    Form for filtering products on product listing page.
    """
    SORT_CHOICES = [
        ('newest', 'Newest'),
        ('price_low', 'Price: Low to High'),
        ('price_high', 'Price: High to Low'),
        ('rating', 'Highest Rated'),
        ('bestseller', 'Best Seller'),
    ]

    categories = forms.ModelMultipleChoiceField(
        queryset=None,  # Set in __init__
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input',
            'aria-label': 'Category'
        })
    )
    
    brands = forms.ModelMultipleChoiceField(
        queryset=None,  # Set in __init__
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={
            'class': 'form-check-input',
            'aria-label': 'Brand'
        })
    )
    
    min_price = forms.DecimalField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Min price',
            'aria-label': 'Minimum price'
        })
    )
    
    max_price = forms.DecimalField(
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Max price',
            'aria-label': 'Maximum price'
        })
    )
    
    min_rating = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=5,
        widget=forms.Select(
            choices=[('', 'All Ratings')] + [(i, f'{i}+ Stars') for i in range(1, 6)],
            attrs={'class': 'form-select', 'aria-label': 'Minimum rating'}
        )
    )
    
    sort_by = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        initial='newest',
        widget=forms.Select(attrs={
            'class': 'form-select',
            'aria-label': 'Sort by'
        })
    )

    def __init__(self, *args, **kwargs):
        """Initialize form with dynamic querysets."""
        from .models import Category, Brand
        super().__init__(*args, **kwargs)
        self.fields['categories'].queryset = Category.objects.filter(is_active=True)
        self.fields['brands'].queryset = Brand.objects.filter(is_active=True)


class ProductSearchForm(forms.Form):
    """
    Form for searching products.
    """
    query = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search products...',
            'aria-label': 'Search products'
        })
    )


# ============================================================================
# CART & CHECKOUT FORMS
# ============================================================================

class CartItemForm(forms.ModelForm):
    """
    Form for managing cart items.
    """
    class Meta:
        model = CartItem
        fields = ('quantity', 'selected_color')
        widgets = {
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '100',
                'aria-label': 'Quantity'
            }),
            'selected_color': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Select color',
                'aria-label': 'Color'
            })
        }

    def clean_quantity(self):
        """Validate quantity."""
        quantity = self.cleaned_data.get('quantity')
        if quantity < 1:
            raise ValidationError('Quantity must be at least 1.')
        if quantity > 100:
            raise ValidationError('Quantity cannot exceed 100.')
        return quantity


class ShippingAddressForm(forms.ModelForm):
    """
    Form for shipping address during checkout.
    """
    class Meta:
        model = ShippingAddress
        fields = [
            'full_name', 'phone_number', 'email',
            'street_address_1', 'street_address_2',
            'city', 'state', 'postal_code', 'country'
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Full name',
                'aria-label': 'Full name'
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone number',
                'aria-label': 'Phone number'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email address',
                'aria-label': 'Email'
            }),
            'street_address_1': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Street address 1',
                'aria-label': 'Street address 1'
            }),
            'street_address_2': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Street address 2 (optional)',
                'aria-label': 'Street address 2'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'City',
                'aria-label': 'City'
            }),
            'state': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'State/Province',
                'aria-label': 'State'
            }),
            'postal_code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'ZIP/Postal Code',
                'aria-label': 'Postal code'
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Country',
                'aria-label': 'Country'
            })
        }

    def clean_phone_number(self):
        """Validate phone number."""
        phone = self.cleaned_data.get('phone_number')
        if phone and not re.match(r'^\+?1?\d{9,15}$', phone.replace('-', '').replace(' ', '')):
            raise ValidationError('Please enter a valid phone number.')
        return phone


class ShippingMethodForm(forms.Form):
    """
    Form for selecting shipping method during checkout.
    """
    shipping_method = forms.ModelChoiceField(
        queryset=None,  # Set in __init__
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input',
            'aria-label': 'Shipping method'
        })
    )

    def __init__(self, *args, **kwargs):
        """Initialize form with active shipping methods."""
        from .models import ShippingMethod
        super().__init__(*args, **kwargs)
        self.fields['shipping_method'].queryset = ShippingMethod.objects.filter(is_active=True)


class PaymentMethodForm(forms.Form):
    """
    Form for selecting payment method.
    """
    PAYMENT_METHOD_CHOICES = [
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('paypal', 'PayPal'),
        ('apple_pay', 'Apple Pay'),
        ('google_pay', 'Google Pay'),
    ]

    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHOD_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input',
            'aria-label': 'Payment method'
        })
    )

    save_card = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'aria-label': 'Save this card for future purchases'
        }),
        label='Save this card for future purchases'
    )


class CreditCardForm(forms.Form):
    """
    Form for credit card payment.
    Note: In production, use Stripe's tokenization to avoid storing card data.
    """
    card_number = forms.CharField(
        max_length=19,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '1234 5678 9012 3456',
            'aria-label': 'Card number',
            'inputmode': 'numeric'
        })
    )
    
    cardholder_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Name on card',
            'aria-label': 'Cardholder name'
        })
    )
    
    expiry_month = forms.IntegerField(
        min_value=1,
        max_value=12,
        widget=forms.Select(
            choices=[(i, f'{i:02d}') for i in range(1, 13)],
            attrs={'class': 'form-select', 'aria-label': 'Expiry month'}
        )
    )
    
    expiry_year = forms.IntegerField(
        widget=forms.Select(
            choices=[(i, str(i)) for i in range(2024, 2035)],
            attrs={'class': 'form-select', 'aria-label': 'Expiry year'}
        )
    )
    
    cvv = forms.CharField(
        max_length=4,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '123',
            'aria-label': 'CVV',
            'inputmode': 'numeric'
        })
    )

    def clean_card_number(self):
        """Validate card number."""
        card = self.cleaned_data.get('card_number').replace(' ', '')
        if not card.isdigit() or len(card) < 13 or len(card) > 19:
            raise ValidationError('Please enter a valid card number.')
        return card

    def clean_cvv(self):
        """Validate CVV."""
        cvv = self.cleaned_data.get('cvv')
        if not cvv.isdigit() or len(cvv) not in [3, 4]:
            raise ValidationError('Please enter a valid CVV.')
        return cvv


class CouponForm(forms.Form):
    """
    Form for applying coupon codes.
    """
    coupon_code = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter coupon code',
            'aria-label': 'Coupon code'
        })
    )


# ============================================================================
# REVIEW & RATING FORMS
# ============================================================================

class ReviewForm(forms.ModelForm):
    """
    Form for writing product reviews.
    """
    class Meta:
        model = Review
        fields = ('title', 'content', 'rating')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Review title',
                'maxlength': '200',
                'aria-label': 'Review title'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Share your experience with this product...',
                'rows': 5,
                'aria-label': 'Review content'
            }),
            'rating': forms.RadioSelect(
                choices=[(i, f'{i} Star{"s" if i != 1 else ""}') for i in range(1, 6)],
                attrs={'class': 'form-check-input', 'aria-label': 'Rating'}
            )
        }

    def clean(self):
        """Validate review content."""
        cleaned_data = super().clean()
        content = cleaned_data.get('content', '')
        if len(content) < 10:
            raise ValidationError('Review must be at least 10 characters long.')
        if len(content) > 5000:
            raise ValidationError('Review cannot exceed 5000 characters.')
        return cleaned_data


# ============================================================================
# USER PROFILE & ACCOUNT FORMS
# ============================================================================

class UserProfileForm(forms.ModelForm):
    """
    Form for updating user profile.
    """
    first_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'aria-label': 'First name'
        })
    )
    
    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'aria-label': 'Last name'
        })
    )

    class Meta:
        model = UserProfile
        fields = ('bio', 'date_of_birth', 'gender', 'newsletter_subscribed', 'language', 'preferred_currency')
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Tell us about yourself',
                'aria-label': 'Bio'
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'aria-label': 'Date of birth'
            }),
            'gender': forms.Select(attrs={
                'class': 'form-select',
                'aria-label': 'Gender'
            }),
            'newsletter_subscribed': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'aria-label': 'Subscribe to newsletter'
            }),
            'language': forms.Select(attrs={
                'class': 'form-select',
                'aria-label': 'Preferred language'
            }),
            'preferred_currency': forms.TextInput(attrs={
                'class': 'form-control',
                'aria-label': 'Preferred currency'
            })
        }

    def __init__(self, *args, **kwargs):
        """Initialize form with user data."""
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name


# ============================================================================
# CONTACT & NEWSLETTER FORMS
# ============================================================================

class ContactForm(forms.ModelForm):
    """
    Form for contact page inquiries.
    """
    class Meta:
        model = ContactMessage
        fields = ('name', 'email', 'subject', 'message')
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your name',
                'aria-label': 'Name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your email',
                'aria-label': 'Email'
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Subject',
                'aria-label': 'Subject'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Your message...',
                'rows': 6,
                'aria-label': 'Message'
            })
        }


class NewsletterForm(forms.Form):
    """
    Form for newsletter subscription.
    """
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email',
            'aria-label': 'Email for newsletter'
        })
    )
    
    agree_privacy = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input',
            'aria-label': 'I agree to privacy policy'
        }),
        label='I agree to our privacy policy'
    )
