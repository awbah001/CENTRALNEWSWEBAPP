from unicodedata import category
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils.text import slugify
from taggit.managers import TaggableManager
from simple_history.models import HistoricalRecords
from ckeditor.fields import RichTextField
from django.db.models import Count, Q
from django.core.cache import cache
from django.db.models.signals import post_save
from django.dispatch import receiver

# Create your models here.

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True, help_text="Upload your profile picture")
    bio = models.TextField(max_length=500, blank=True, help_text="Tell us about yourself")
    phone = models.CharField(max_length=20, blank=True, help_text="Your phone number")
    website = models.URLField(blank=True, help_text="Your website URL")
    location = models.CharField(max_length=100, blank=True, help_text="Your location")
    date_of_birth = models.DateField(blank=True, null=True, help_text="Your date of birth")
    date_created = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def get_profile_image_url(self):
        """Get the profile image URL or return default"""
        if self.profile_image:
            return self.profile_image.url
        return '/static/img/user.png'

    def get_full_name(self):
        """Get user's full name"""
        return f"{self.user.first_name} {self.user.last_name}".strip() or self.user.username

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create a UserProfile when a User is created"""
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save the UserProfile when a User is saved"""
    if hasattr(instance, 'profile'):
        instance.profile.save()

class Category(models.Model):
    name = models.CharField(max_length=250)
    slug = models.SlugField(max_length=250, blank=True)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='category_images/', blank=True, null=True)
    status = models.CharField(max_length=2, choices=(("1",'Active'), ("2",'Inactive')), default=1)
    date_created = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now = True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('category-posts', kwargs={'slug': self.slug})

    def get_post_count(self):
        return self.post_set.filter(status='1').count()

class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, default="")
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('pending_approval', 'Pending Approval'),
        ('published', 'Published'),
        ('rejected', 'Rejected'),
    )

    title = models.TextField()
    subtitle = models.TextField(blank=True, null=True)
    slug = models.SlugField(max_length=500, unique=True, blank=True)
    short_description = models.TextField()
    content = RichTextField()
    # Banner fields - can be either image or video
    banner_path = models.ImageField(upload_to='news_bannner', blank=True, null=True, help_text="Banner image")
    banner_video = models.FileField(upload_to='news_bannner_videos', blank=True, null=True, help_text="Banner video")
    banner_type = models.CharField(max_length=10, choices=(("image",'Image'), ("video",'Video')), default="image", help_text="Type of banner media")
    # Video fields
    video_file = models.FileField(upload_to='news_videos', blank=True, null=True, help_text="Upload video file (MP4, AVI, MOV, etc.)")
    video_url = models.URLField(blank=True, null=True, help_text="Or provide a video URL (YouTube, Vimeo, etc.)")
    is_video_post = models.BooleanField(default=False, help_text="Check if this post contains a video")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    meta_keywords = models.TextField()
    meta_description = models.TextField(blank=True, null=True)
    view_count = models.PositiveIntegerField(default=0)
    featured = models.BooleanField(default=False)
    allow_comments = models.BooleanField(default=True)
    tags = TaggableManager(blank=True)
    history = HistoricalRecords()
    published_at = models.DateTimeField(blank=True, null=True, help_text="Schedule the post to be published at a future date.")
    date_created = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now = True)

    class Meta:
        ordering = ['-date_created']

    def __str__(self):
        return f"{self.title} - {self.user.username}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('view-post', kwargs={'pk': self.pk, 'slug': self.slug})

    def has_video(self):
        """Check if the post has a video (either file or URL)"""
        return bool(self.video_file or self.video_url)

    def get_video_type(self):
        """Determine if video is file or URL"""
        if self.video_file:
            return 'file'
        elif self.video_url:
            return 'url'
        return None

    def get_banner_url(self):
        """Get the banner URL (image or video)"""
        if self.banner_type == 'video' and self.banner_video:
            return self.banner_video.url
        elif self.banner_type == 'image' and self.banner_path:
            return self.banner_path.url
        return None

    def has_banner(self):
        """Check if the post has a banner"""
        return bool(self.get_banner_url())

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1
        self.save(update_fields=['view_count'])

    def get_related_posts(self, limit=5):
        """Get related posts based on category and tags"""
        related = Post.objects.filter(
            Q(category=self.category) | Q(tags__in=self.tags.all()),
            status='1'
        ).exclude(id=self.id).distinct()[:limit]
        return related

    def get_comment_count(self):
        """Get the number of comments for this post"""
        return self.comment_set.count()

    @classmethod
    def get_popular_posts(cls, days=7, limit=10):
        """Get popular posts based on view count"""
        from datetime import timedelta
        cutoff_date = timezone.now() - timedelta(days=days)
        return cls.objects.filter(
            status='1',
            date_created__gte=cutoff_date
        ).order_by('-view_count')[:limit]

    @classmethod
    def search(cls, query):
        """Search posts by title, content, and tags"""
        return cls.objects.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(short_description__icontains=query) |
            Q(tags__name__icontains=query),
            status='1'
        ).distinct()

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, default="")
    name = models.CharField(max_length=250)
    email = models.CharField(max_length=250)
    subject = models.CharField(max_length=250)
    message = models.TextField()
    approved = models.BooleanField(default=False)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    date_created = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now = True)

    class Meta:
        ordering = ['-date_created']

    def __str__(self):
        return f"{self.name} - {self.post.title}"

    def get_replies(self):
        """Get all replies to this comment"""
        return self.replies.filter(approved=True)

class Newsletter(models.Model):
    email = models.EmailField(unique=True)
    subscribed = models.BooleanField(default=True)
    date_subscribed = models.DateTimeField(default=timezone.now)
    date_unsubscribed = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.email

class Contact(models.Model):
    STATUS_CHOICES = (
        ('new', 'New'),
        ('read', 'Read'),
        ('replied', 'Replied'),
        ('archived', 'Archived'),
    )

    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='new')
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    date_created = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_created']
        verbose_name_plural = "Contact Messages"

    def __str__(self):
        return f"{self.name} - {self.subject} ({self.status})"

    def get_short_message(self):
        """Return first 100 characters of message"""
        return self.message[:100] + "..." if len(self.message) > 100 else self.message

class Advertisement(models.Model):
    AD_TYPES = (
        ('banner', 'Banner Ad'),
        ('sidebar', 'Sidebar Ad'),
        ('article', 'Article Ad'),
        ('popup', 'Popup Ad'),
        ('video', 'Video Ad'),
    )

    POSITIONS = (
        ('header', 'Header'),
        ('sidebar', 'Sidebar'),
        ('footer', 'Footer'),
        ('content', 'Content'),
        ('popup', 'Popup'),
    )

    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('scheduled', 'Scheduled'),
        ('expired', 'Expired'),
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    ad_type = models.CharField(max_length=20, choices=AD_TYPES, default='banner')
    position = models.CharField(max_length=20, choices=POSITIONS, default='sidebar')

    # Media
    image = models.ImageField(upload_to='ads/', blank=True, null=True, help_text="Ad image")
    video = models.FileField(upload_to='ads/videos/', blank=True, null=True, help_text="Ad video")
    external_url = models.URLField(blank=True, help_text="External link for the ad")

    # Targeting
    target_categories = models.ManyToManyField(Category, blank=True, help_text="Target specific categories")
    target_all_categories = models.BooleanField(default=True, help_text="Show on all categories")

    # Scheduling
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(blank=True, null=True)

    # Status and tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    priority = models.IntegerField(default=1, help_text="Higher number = higher priority")

    # Performance tracking
    impressions = models.PositiveIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)

    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ads_created')
    date_created = models.DateTimeField(default=timezone.now)
    date_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-priority', '-date_created']
        verbose_name_plural = "Advertisements"

    def __str__(self):
        return f"{self.title} ({self.get_ad_type_display()})"

    def is_active(self):
        """Check if ad is currently active"""
        now = timezone.now()
        if self.status != 'active':
            return False
        if self.start_date > now:
            return False
        if self.end_date and self.end_date < now:
            return False
        return True

    def get_click_through_rate(self):
        """Calculate click-through rate"""
        if self.impressions == 0:
            return 0
        return round((self.clicks / self.impressions) * 100, 2)

    def increment_impression(self):
        """Increment impression count"""
        self.impressions += 1
        self.save(update_fields=['impressions'])

    def increment_click(self):
        """Increment click count"""
        self.clicks += 1
        self.save(update_fields=['clicks'])

    def get_media_url(self):
        """Get the appropriate media URL"""
        if self.video:
            return self.video.url
        elif self.image:
            return self.image.url
        return None

class AdClick(models.Model):
    """Track individual ad clicks for detailed analytics"""
    advertisement = models.ForeignKey(Advertisement, on_delete=models.CASCADE, related_name='click_logs')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    referrer = models.URLField(blank=True)
    timestamp = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Click on {self.advertisement.title} at {self.timestamp}"

class AdImpression(models.Model):
    """Track individual ad impressions for detailed analytics"""
    advertisement = models.ForeignKey(Advertisement, on_delete=models.CASCADE, related_name='impression_logs')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    page_url = models.URLField(blank=True)
    timestamp = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Impression of {self.advertisement.title} at {self.timestamp}"

class SiteSettings(models.Model):
    site_name = models.CharField(max_length=100, default="Central University News")
    site_description = models.TextField(blank=True)
    site_logo = models.ImageField(upload_to='site/', blank=True, null=True)
    site_favicon = models.ImageField(upload_to='site/', blank=True, null=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_address = models.TextField(blank=True)
    social_facebook = models.URLField(blank=True)
    social_twitter = models.URLField(blank=True)
    social_instagram = models.URLField(blank=True)
    social_youtube = models.URLField(blank=True)
    analytics_code = models.TextField(blank=True, help_text="Google Analytics or other tracking code")
    maintenance_mode = models.BooleanField(default=False)
    date_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return self.site_name

    @classmethod
    def get_settings(cls):
        """Get or create site settings"""
        settings, created = cls.objects.get_or_create(pk=1)
        return settings

class Bookmark(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='bookmarked_by')
    date_created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')
        ordering = ['-date_created']

    def __str__(self):
        return f"{self.user.username} bookmarked {self.post.title}"