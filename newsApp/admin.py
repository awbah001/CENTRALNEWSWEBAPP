from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User, Group
from . import models
from django.utils import timezone
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.template.response import TemplateResponse

# Custom User Admin with Editor functionality
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff', 'is_superuser', 'get_user_role', 'date_joined']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'groups', 'date_joined']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering = ['-date_joined']
    
    def get_user_role(self, obj):
        if obj.is_superuser:
            return format_html('<span style="color: #dc3545; font-weight: bold;">Super Admin</span>')
        elif obj.groups.filter(name='Editors').exists():
            return format_html('<span style="color: #0d6efd; font-weight: bold;">Editor</span>')
        elif obj.is_staff:
            return format_html('<span style="color: #198754; font-weight: bold;">Staff</span>')
        else:
            return format_html('<span style="color: #6c757d;">User</span>')
    get_user_role.short_description = 'Role'
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('groups')
    
    actions = ['make_editor', 'remove_editor', 'activate_users', 'deactivate_users']
    
    def make_editor(self, request, queryset):
        editor_group, created = Group.objects.get_or_create(name='Editors')
        updated = 0
        for user in queryset:
            if not user.is_superuser:  # Don't modify superusers
                user.groups.add(editor_group)
                user.is_staff = True
                user.save()
                updated += 1
        self.message_user(request, f'{updated} users were successfully made editors.')
    make_editor.short_description = "Make selected users editors"
    
    def remove_editor(self, request, queryset):
        editor_group = Group.objects.filter(name='Editors').first()
        if editor_group:
            updated = 0
            for user in queryset:
                if not user.is_superuser:  # Don't modify superusers
                    user.groups.remove(editor_group)
                    # Only remove staff status if user is not in other staff groups
                    if not user.groups.filter(name__in=['Editors', 'Administrators']).exists():
                        user.is_staff = False
                    user.save()
                    updated += 1
            self.message_user(request, f'{updated} users were successfully removed from editors.')
    remove_editor.short_description = "Remove editor status from selected users"
    
    def activate_users(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} users were successfully activated.')
    activate_users.short_description = "Activate selected users"
    
    def deactivate_users(self, request, queryset):
        # Don't allow deactivating superusers
        non_superusers = queryset.filter(is_superuser=False)
        updated = non_superusers.update(is_active=False)
        self.message_user(request, f'{updated} users were successfully deactivated.')
    deactivate_users.short_description = "Deactivate selected users"

    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('<id>/make_editor/', self.admin_site.admin_view(self.make_editor_view), name='user-make-editor'),
            path('<id>/remove_editor/', self.admin_site.admin_view(self.remove_editor_view), name='user-remove-editor'),
        ]
        return custom_urls + urls

    def make_editor_view(self, request, id, *args, **kwargs):
        user = self.get_object(request, id)
        if not user:
            self.message_user(request, 'User not found.', level=messages.ERROR)
            return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/admin/auth/user/'))
        if user.is_superuser:
            self.message_user(request, 'Cannot modify superuser.', level=messages.ERROR)
            return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/admin/auth/user/'))
        editor_group, created = Group.objects.get_or_create(name='Editors')
        user.groups.add(editor_group)
        user.is_staff = True
        user.save()
        self.message_user(request, f'User {user.username} was successfully made an editor.', level=messages.SUCCESS)
        return HttpResponseRedirect(reverse('admin:auth_user_change', args=[user.pk]))

    def remove_editor_view(self, request, id, *args, **kwargs):
        user = self.get_object(request, id)
        if not user:
            self.message_user(request, 'User not found.', level=messages.ERROR)
            return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/admin/auth/user/'))
        if user.is_superuser:
            self.message_user(request, 'Cannot modify superuser.', level=messages.ERROR)
            return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/admin/auth/user/'))
        editor_group = Group.objects.filter(name='Editors').first()
        if editor_group:
            user.groups.remove(editor_group)
            # Only remove staff status if user is not in other staff groups
            if not user.groups.filter(name__in=['Editors', 'Administrators']).exists():
                user.is_staff = False
            user.save()
            self.message_user(request, f'User {user.username} was successfully removed from editors.', level=messages.SUCCESS)
        else:
            self.message_user(request, 'Editors group does not exist.', level=messages.ERROR)
        return HttpResponseRedirect(reverse('admin:auth_user_change', args=[user.pk]))

    def change_view(self, request, object_id, form_url='', extra_context=None):
        extra_context = extra_context or {}
        user = self.get_object(request, object_id)
        show_make_editor = False
        show_remove_editor = False
        if user and not user.is_superuser:
            if not user.groups.filter(name='Editors').exists():
                show_make_editor = True
            else:
                show_remove_editor = True
        extra_context['show_make_editor'] = show_make_editor
        extra_context['show_remove_editor'] = show_remove_editor
        extra_context['make_editor_url'] = reverse('admin:user-make-editor', args=[object_id])
        extra_context['remove_editor_url'] = reverse('admin:user-remove-editor', args=[object_id])
        return super().change_view(request, object_id, form_url, extra_context=extra_context)

# Unregister the default User admin and register our custom one
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(models.UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_full_name', 'phone', 'location', 'date_created']
    list_filter = ['date_created', 'date_updated']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'user__email', 'phone', 'location']
    readonly_fields = ['date_created', 'date_updated']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'profile_image')
        }),
        ('Personal Information', {
            'fields': ('bio', 'phone', 'website', 'location', 'date_of_birth')
        }),
        ('Timestamps', {
            'fields': ('date_created', 'date_updated'),
            'classes': ('collapse',)
        }),
    )
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Full Name'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')

@admin.register(models.Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'post_count', 'date_created']
    list_filter = ['status', 'date_created']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['name']
    
    def post_count(self, obj):
        return obj.get_post_count()
    post_count.short_description = 'Posts'
    
    def has_add_permission(self, request):
        # Only superusers can add categories
        return request.user.is_superuser
    
    def has_delete_permission(self, request, obj=None):
        # Only superusers can delete categories
        return request.user.is_superuser
    
    def has_change_permission(self, request, obj=None):
        # Editors and admins can change categories
        return request.user.is_staff
    
    def get_actions(self, request):
        actions = super().get_actions(request)
        # Remove delete action for non-superusers
        if not request.user.is_superuser and 'delete_selected' in actions:
            del actions['delete_selected']
        return actions

@admin.register(models.Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'user', 'status', 'featured', 'view_count', 'date_created', 'get_banner_preview']
    list_filter = ['status', 'featured', 'category', 'date_created', 'is_video_post']
    search_fields = ['title', 'content', 'short_description']
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ['view_count', 'date_created', 'date_updated']
    # Removed filter_horizontal for tags as it's a TaggableManager, not a ManyToManyField
    date_hierarchy = 'date_created'
    ordering = ['-date_created']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'short_description', 'content', 'category', 'user')
        }),
        ('Media', {
            'fields': ('banner_type', 'banner_path', 'banner_video', 'video_file', 'video_url', 'is_video_post')
        }),
        ('SEO & Settings', {
            'fields': ('meta_keywords', 'meta_description', 'tags', 'featured', 'allow_comments')
        }),
        ('Status', {
            'fields': ('status', 'view_count')
        }),
        ('Timestamps', {
            'fields': ('date_created', 'date_updated'),
            'classes': ('collapse',)
        }),
    )
    
    def get_banner_preview(self, obj):
        if obj.banner_path:
            return format_html('<img src="{}" style="max-height: 50px; max-width: 100px;" />', obj.banner_path.url)
        elif obj.banner_video:
            return format_html('<span style="color: blue;">📹 Video</span>')
        return '-'
    get_banner_preview.short_description = 'Banner'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('category', 'user')
    
    def has_delete_permission(self, request, obj=None):
        # Only superusers can delete posts
        return request.user.is_superuser
    
    def has_add_permission(self, request):
        # Editors and admins can add posts
        return request.user.is_staff
    
    def has_change_permission(self, request, obj=None):
        # Editors and admins can change posts
        return request.user.is_staff
    
    def get_actions(self, request):
        actions = super().get_actions(request)
        # Remove delete action for non-superusers
        if not request.user.is_superuser and 'delete_selected' in actions:
            del actions['delete_selected']
        return actions
    
    actions = ['make_published', 'make_unpublished', 'make_featured', 'remove_featured']
    
    def make_published(self, request, queryset):
        updated = queryset.update(status='1')
        self.message_user(request, f'{updated} posts were successfully marked as published.')
    make_published.short_description = "Mark selected posts as published"
    
    def make_unpublished(self, request, queryset):
        updated = queryset.update(status='2')
        self.message_user(request, f'{updated} posts were successfully marked as unpublished.')
    make_unpublished.short_description = "Mark selected posts as unpublished"
    
    def make_featured(self, request, queryset):
        updated = queryset.update(featured=True)
        self.message_user(request, f'{updated} posts were successfully marked as featured.')
    make_featured.short_description = "Mark selected posts as featured"
    
    def remove_featured(self, request, queryset):
        updated = queryset.update(featured=False)
        self.message_user(request, f'{updated} posts were successfully unmarked as featured.')
    remove_featured.short_description = "Remove featured status from selected posts"

@admin.register(models.Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'post', 'approved', 'date_created']
    list_filter = ['approved', 'date_created']
    search_fields = ['name', 'email', 'subject', 'message', 'post__title']
    readonly_fields = ['date_created', 'date_updated']
    date_hierarchy = 'date_created'
    ordering = ['-date_created']
    
    fieldsets = (
        ('Comment Information', {
            'fields': ('post', 'name', 'email', 'subject', 'message', 'parent')
        }),
        ('Status', {
            'fields': ('approved',)
        }),
        ('Timestamps', {
            'fields': ('date_created', 'date_updated'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_comments', 'disapprove_comments']
    
    def approve_comments(self, request, queryset):
        updated = queryset.update(approved=True)
        self.message_user(request, f'{updated} comments were successfully approved.')
    approve_comments.short_description = "Approve selected comments"
    
    def disapprove_comments(self, request, queryset):
        updated = queryset.update(approved=False)
        self.message_user(request, f'{updated} comments were successfully disapproved.')
    disapprove_comments.short_description = "Disapprove selected comments"

@admin.register(models.Newsletter)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ['email', 'subscribed', 'date_subscribed', 'date_unsubscribed']
    list_filter = ['subscribed', 'date_subscribed']
    search_fields = ['email']
    readonly_fields = ['date_subscribed', 'date_unsubscribed']
    date_hierarchy = 'date_subscribed'
    ordering = ['-date_subscribed']
    
    actions = ['subscribe_emails', 'unsubscribe_emails']
    
    def subscribe_emails(self, request, queryset):
        updated = queryset.update(subscribed=True, date_unsubscribed=None)
        self.message_user(request, f'{updated} emails were successfully subscribed.')
    subscribe_emails.short_description = "Subscribe selected emails"
    
    def unsubscribe_emails(self, request, queryset):
        updated = queryset.update(subscribed=False, date_unsubscribed=timezone.now())
        self.message_user(request, f'{updated} emails were successfully unsubscribed.')
    unsubscribe_emails.short_description = "Unsubscribe selected emails"

@admin.register(models.Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'status', 'date_created', 'get_short_message']
    list_filter = ['status', 'date_created']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['date_created', 'date_updated', 'ip_address', 'user_agent']
    date_hierarchy = 'date_created'
    ordering = ['-date_created']
    
    fieldsets = (
        ('Contact Information', {
            'fields': ('name', 'email', 'subject', 'message')
        }),
        ('Status & Management', {
            'fields': ('status',)
        }),
        ('Technical Information', {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('date_created', 'date_updated'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_read', 'mark_as_replied', 'mark_as_archived']
    
    def get_short_message(self, obj):
        return obj.get_short_message()
    get_short_message.short_description = 'Message Preview'
    
    def mark_as_read(self, request, queryset):
        updated = queryset.update(status='read')
        self.message_user(request, f'{updated} messages were marked as read.')
    mark_as_read.short_description = "Mark selected messages as read"
    
    def mark_as_replied(self, request, queryset):
        updated = queryset.update(status='replied')
        self.message_user(request, f'{updated} messages were marked as replied.')
    mark_as_replied.short_description = "Mark selected messages as replied"
    
    def mark_as_archived(self, request, queryset):
        updated = queryset.update(status='archived')
        self.message_user(request, f'{updated} messages were marked as archived.')
    mark_as_archived.short_description = "Mark selected messages as archived"
    
    def has_add_permission(self, request):
        # Don't allow adding contact messages manually
        return False

class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ['title', 'ad_type', 'position', 'status', 'priority', 'impressions', 'clicks', 'ctr', 'date_created']
    list_filter = ['ad_type', 'position', 'status', 'target_all_categories', 'date_created']
    search_fields = ['title', 'description']
    readonly_fields = ['impressions', 'clicks', 'date_created', 'date_updated']
    filter_horizontal = ['target_categories']
    date_hierarchy = 'date_created'
    ordering = ['-priority', '-date_created']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'ad_type', 'position', 'status', 'priority')
        }),
        ('Media', {
            'fields': ('image', 'video', 'external_url')
        }),
        ('Targeting', {
            'fields': ('target_all_categories', 'target_categories')
        }),
        ('Scheduling', {
            'fields': ('start_date', 'end_date')
        }),
        ('Performance', {
            'fields': ('impressions', 'clicks'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'date_created', 'date_updated'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_ads', 'deactivate_ads', 'reset_stats']
    
    def ctr(self, obj):
        """Display click-through rate"""
        return f"{obj.get_click_through_rate()}%"
    ctr.short_description = 'CTR'
    
    def activate_ads(self, request, queryset):
        updated = queryset.update(status='active')
        self.message_user(request, f'{updated} advertisements were activated.')
    activate_ads.short_description = "Activate selected advertisements"
    
    def deactivate_ads(self, request, queryset):
        updated = queryset.update(status='inactive')
        self.message_user(request, f'{updated} advertisements were deactivated.')
    deactivate_ads.short_description = "Deactivate selected advertisements"
    
    def reset_stats(self, request, queryset):
        updated = queryset.update(impressions=0, clicks=0)
        self.message_user(request, f'Statistics reset for {updated} advertisements.')
    reset_stats.short_description = "Reset statistics for selected advertisements"
    
    def save_model(self, request, obj, form, change):
        if not change:  # Only set created_by for new objects
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

class AdClickAdmin(admin.ModelAdmin):
    list_display = ['advertisement', 'user', 'ip_address', 'timestamp']
    list_filter = ['timestamp', 'advertisement__ad_type']
    search_fields = ['advertisement__title', 'ip_address', 'user__username']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    def has_add_permission(self, request):
        # Don't allow manual creation of click logs
        return False
    
    def has_change_permission(self, request, obj=None):
        # Don't allow editing click logs
        return False

class AdImpressionAdmin(admin.ModelAdmin):
    list_display = ['advertisement', 'user', 'ip_address', 'page_url', 'timestamp']
    list_filter = ['timestamp', 'advertisement__ad_type']
    search_fields = ['advertisement__title', 'ip_address', 'user__username', 'page_url']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    def has_add_permission(self, request):
        # Don't allow manual creation of impression logs
        return False
    
    def has_change_permission(self, request, obj=None):
        # Don't allow editing impression logs
        return False

@admin.register(models.Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ['title', 'ad_type', 'position', 'status', 'priority', 'impressions', 'clicks', 'ctr', 'date_created']
    list_filter = ['ad_type', 'position', 'status', 'target_all_categories', 'date_created']
    search_fields = ['title', 'description']
    readonly_fields = ['impressions', 'clicks', 'date_created', 'date_updated']
    filter_horizontal = ['target_categories']
    date_hierarchy = 'date_created'
    ordering = ['-priority', '-date_created']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'ad_type', 'position', 'status', 'priority')
        }),
        ('Media', {
            'fields': ('image', 'video', 'external_url')
        }),
        ('Targeting', {
            'fields': ('target_all_categories', 'target_categories')
        }),
        ('Scheduling', {
            'fields': ('start_date', 'end_date')
        }),
        ('Performance', {
            'fields': ('impressions', 'clicks'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'date_created', 'date_updated'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_ads', 'deactivate_ads', 'reset_stats']
    
    def ctr(self, obj):
        """Display click-through rate"""
        return f"{obj.get_click_through_rate()}%"
    ctr.short_description = 'CTR'
    
    def activate_ads(self, request, queryset):
        updated = queryset.update(status='active')
        self.message_user(request, f'{updated} advertisements were activated.')
    activate_ads.short_description = "Activate selected advertisements"
    
    def deactivate_ads(self, request, queryset):
        updated = queryset.update(status='inactive')
        self.message_user(request, f'{updated} advertisements were deactivated.')
    deactivate_ads.short_description = "Deactivate selected advertisements"
    
    def reset_stats(self, request, queryset):
        updated = queryset.update(impressions=0, clicks=0)
        self.message_user(request, f'Statistics reset for {updated} advertisements.')
    reset_stats.short_description = "Reset statistics for selected advertisements"
    
    def save_model(self, request, obj, form, change):
        if not change:  # Only set created_by for new objects
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(models.AdClick)
class AdClickAdmin(admin.ModelAdmin):
    list_display = ['advertisement', 'user', 'ip_address', 'timestamp']
    list_filter = ['timestamp', 'advertisement__ad_type']
    search_fields = ['advertisement__title', 'ip_address', 'user__username']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    def has_add_permission(self, request):
        # Don't allow manual creation of click logs
        return False
    
    def has_change_permission(self, request, obj=None):
        # Don't allow editing click logs
        return False

@admin.register(models.AdImpression)
class AdImpressionAdmin(admin.ModelAdmin):
    list_display = ['advertisement', 'user', 'ip_address', 'page_url', 'timestamp']
    list_filter = ['timestamp', 'advertisement__ad_type']
    search_fields = ['advertisement__title', 'ip_address', 'user__username', 'page_url']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    def has_add_permission(self, request):
        # Don't allow manual creation of impression logs
        return False
    
    def has_change_permission(self, request, obj=None):
        # Don't allow editing impression logs
        return False

@admin.register(models.SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ['site_name', 'contact_email', 'maintenance_mode', 'date_updated']
    readonly_fields = ['date_updated']
    
    def has_add_permission(self, request):
        # Only superusers can add site settings
        return request.user.is_superuser and not models.SiteSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # Don't allow deletion of site settings
        return False
    
    def has_change_permission(self, request, obj=None):
        # Editors and admins can change site settings
        return request.user.is_staff

# Customize admin site
admin.site.site_header = "Central University News Administration"
admin.site.site_title = "Central News Admin"
admin.site.index_title = "Welcome to Central University News Administration"