from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from . import models
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field
from crispy_forms.bootstrap import PrependedText

class UpdateProfile(forms.ModelForm):
    username = forms.CharField(max_length=250,help_text="The Username field is required.")
    email = forms.EmailField(max_length=250, help_text="The Email field is required.")
    first_name = forms.CharField(max_length=250, help_text="The First Name field is required.")
    last_name = forms.CharField(max_length=250, help_text="The Last Name field is required.")
    current_password = forms.CharField(max_length=250)
    
    # Profile fields
    profile_image = forms.ImageField(required=False, help_text="Upload your profile picture")
    bio = forms.CharField(widget=forms.Textarea(attrs={'rows': 4}), required=False, help_text="Tell us about yourself")
    phone = forms.CharField(max_length=20, required=False, help_text="Your phone number")
    website = forms.URLField(required=False, help_text="Your website URL")
    location = forms.CharField(max_length=100, required=False, help_text="Your location")
    date_of_birth = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}), help_text="Your date of birth")

    class Meta:
        model = User
        fields = ('email', 'username','first_name', 'last_name')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and hasattr(self.instance, 'profile'):
            # Initialize profile fields with existing data
            self.fields['profile_image'].initial = self.instance.profile.profile_image
            self.fields['bio'].initial = self.instance.profile.bio
            self.fields['phone'].initial = self.instance.profile.phone
            self.fields['website'].initial = self.instance.profile.website
            self.fields['location'].initial = self.instance.profile.location
            self.fields['date_of_birth'].initial = self.instance.profile.date_of_birth

    def clean_current_password(self):
        if not self.instance.check_password(self.cleaned_data['current_password']):
            raise ValidationError("Password is Incorrect")

    def clean_email(self):
        email = self.cleaned_data['email']
        try:
            user = User.objects.exclude(id=self.cleaned_data['id']).get(email = email)
        except Exception as e:
            return email
        raise ValidationError("This Email is already taken.")

    def clean_username(self):
        username = self.cleaned_data['username']
        try:
            user = User.objects.exclude(id=self.cleaned_data['id']).get(username = username)
        except Exception as e:
            return username
        raise ValidationError("This Username is already taken.")

    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            # Save profile data
            if hasattr(user, 'profile'):
                profile = user.profile
                profile.bio = self.cleaned_data.get('bio', '')
                profile.phone = self.cleaned_data.get('phone', '')
                profile.website = self.cleaned_data.get('website', '')
                profile.location = self.cleaned_data.get('location', '')
                profile.date_of_birth = self.cleaned_data.get('date_of_birth')
                
                # Handle profile image
                if 'profile_image' in self.files:
                    profile.profile_image = self.files['profile_image']
                
                profile.save()
        return user

class UpdatePasswords(PasswordChangeForm):
    old_password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'}), label="Old Password")
    new_password1 = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'}), label="New Password")
    new_password2 = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-control'}), label="Confirm New Password")

    class Meta:
        model = User
        fields = ('old_password','new_password1', 'new_password2')

class savePost(forms.ModelForm):
    title = forms.CharField(max_length="250")
    short_description = forms.CharField(max_length="250")
    content = forms.Textarea()
    banner_path = forms.ImageField(required=False)
    banner_video = forms.FileField(required=False)
    video_file = forms.FileField(required=False)
    video_url = forms.URLField(required=False)
    meta_keywords = forms.CharField(max_length="250")
    meta_description = forms.CharField(max_length="250", required=False)
    featured = forms.BooleanField(required=False)
    allow_comments = forms.BooleanField(required=False, initial=True)

    class Meta:
        model = models.Post
        fields = ('title', 'short_description', 'content', 'category', 'banner_path', 'banner_video', 'banner_type', 'video_file', 'video_url', 'is_video_post', 'status', 'meta_keywords', 'meta_description', 'featured', 'allow_comments', 'tags')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-lg-2'
        self.helper.field_class = 'col-lg-8'
        self.helper.layout = Layout(
            Row(
                Column('title', css_class='form-group col-md-6 mb-0'),
                Column('category', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            'short_description',
            'content',
            Row(
                Column('banner_path', css_class='form-group col-md-6 mb-0'),
                Column('banner_video', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            'banner_type',
            Row(
                Column('video_file', css_class='form-group col-md-6 mb-0'),
                Column('video_url', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            'is_video_post',
            'status',
            Row(
                Column('meta_keywords', css_class='form-group col-md-6 mb-0'),
                Column('meta_description', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('featured', css_class='form-group col-md-6 mb-0'),
                Column('allow_comments', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            'tags',
            Submit('submit', 'Save Post', css_class='btn btn-primary')
        )

class saveComment(forms.ModelForm):
    name = forms.CharField(max_length="250")
    email = forms.CharField(max_length="250")
    subject = forms.CharField(max_length="250")
    message = forms.CharField(max_length="250")

    class Meta:
        model = models.Comment
        fields = ('name', 'email', 'subject', 'message')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-lg-2'
        self.helper.field_class = 'col-lg-8'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='form-group col-md-6 mb-0'),
                Column('email', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            'subject',
            'message',
            Submit('submit', 'Submit Comment', css_class='btn btn-primary')
        )

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-lg-2'
        self.helper.field_class = 'col-lg-8'
        self.helper.layout = Layout(
            Row(
                Column('first_name', css_class='form-group col-md-6 mb-0'),
                Column('last_name', css_class='form-group col-md-6 mb-0'),
                css_class='form-row'
            ),
            'username',
            'email',
            'password1',
            'password2',
            Submit('submit', 'Register', css_class='btn btn-primary')
        )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError(_("A user with this email already exists."))
        return email

class SearchForm(forms.Form):
    q = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search articles...',
            'aria-label': 'Search'
        })
    )
    category = forms.ModelChoiceField(
        queryset=models.Category.objects.filter(status='1'),
        required=False,
        empty_label="All Categories",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'get'
        self.helper.form_class = 'form-inline'
        self.helper.layout = Layout(
            Row(
                Column('q', css_class='form-group col-md-4 mb-0'),
                Column('category', css_class='form-group col-md-3 mb-0'),
                Column('date_from', css_class='form-group col-md-2 mb-0'),
                Column('date_to', css_class='form-group col-md-2 mb-0'),
                Column(Submit('submit', 'Search', css_class='btn btn-primary'), css_class='form-group col-md-1 mb-0'),
                css_class='form-row'
            )
        )

class NewsletterSubscriptionForm(forms.ModelForm):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'aria-label': 'Email address'
        })
    )

    class Meta:
        model = models.Newsletter
        fields = ['email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'form-inline'
        self.helper.layout = Layout(
            Row(
                Column('email', css_class='form-group flex-grow-1 mb-0'),
                Column(Submit('submit', 'Subscribe', css_class='btn btn-primary'), css_class='form-group mb-0'),
                css_class='form-row'
            )
        )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if models.Newsletter.objects.filter(email=email, subscribed=True).exists():
            raise ValidationError(_("This email is already subscribed to our newsletter."))
        return email

class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your Name'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your Email'
        })
    )
    subject = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Subject'
        })
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Your Message'
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-lg-2'
        self.helper.field_class = 'col-lg-8'
        self.helper.layout = Layout(
            'name',
            'email',
            'subject',
            'message',
            Submit('submit', 'Send Message', css_class='btn btn-primary')
        )

class CategoryForm(forms.ModelForm):
    class Meta:
        model = models.Category
        fields = ['name', 'description', 'image', 'status']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-lg-2'
        self.helper.field_class = 'col-lg-8'
        self.helper.layout = Layout(
            'name',
            'description',
            'image',
            'status',
            Submit('submit', 'Save Category', css_class='btn btn-primary')
        )

    
