from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from newsApp.models import Post, Category, Comment, Newsletter, SiteSettings

class Command(BaseCommand):
    help = 'Set up editor permissions and groups'

    def handle(self, *args, **options):
        # Create Editor group
        editor_group, created = Group.objects.get_or_create(name='Editors')
        
        if created:
            self.stdout.write(
                self.style.SUCCESS('Successfully created Editors group')
            )
        else:
            self.stdout.write(
                self.style.WARNING('Editors group already exists')
            )

        # Get content types
        post_ct = ContentType.objects.get_for_model(Post)
        category_ct = ContentType.objects.get_for_model(Category)
        comment_ct = ContentType.objects.get_for_model(Comment)
        newsletter_ct = ContentType.objects.get_for_model(Newsletter)
        sitesettings_ct = ContentType.objects.get_for_model(SiteSettings)

        # Define editor permissions (restricted compared to admin)
        editor_permissions = [
            # Post permissions (can manage posts but not delete them)
            (post_ct, 'add_post'),
            (post_ct, 'change_post'),
            (post_ct, 'view_post'),
            
            # Category permissions (can view and change, but not add/delete)
            (category_ct, 'view_category'),
            (category_ct, 'change_category'),
            
            # Comment permissions (can manage comments)
            (comment_ct, 'add_comment'),
            (comment_ct, 'change_comment'),
            (comment_ct, 'view_comment'),
            (comment_ct, 'delete_comment'),
            
            # Newsletter permissions (can manage newsletter subscriptions)
            (newsletter_ct, 'add_newsletter'),
            (newsletter_ct, 'change_newsletter'),
            (newsletter_ct, 'view_newsletter'),
            (newsletter_ct, 'delete_newsletter'),
            
            # Site settings permissions (can view and change, but not add/delete)
            (sitesettings_ct, 'view_sitesettings'),
            (sitesettings_ct, 'change_sitesettings'),
        ]

        # Add permissions to editor group
        permissions_added = 0
        for content_type, codename in editor_permissions:
            try:
                permission = Permission.objects.get(
                    content_type=content_type,
                    codename=codename
                )
                editor_group.permissions.add(permission)
                permissions_added += 1
                self.stdout.write(
                    f'Added permission: {permission.name}'
                )
            except Permission.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'Permission not found: {codename} for {content_type.model}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully set up editor permissions. Added {permissions_added} permissions to Editors group.'
            )
        )

        # Create Administrator group for full access
        admin_group, created = Group.objects.get_or_create(name='Administrators')
        
        if created:
            self.stdout.write(
                self.style.SUCCESS('Successfully created Administrators group')
            )
        else:
            self.stdout.write(
                self.style.WARNING('Administrators group already exists')
            )

        # Add all permissions to admin group
        all_permissions = Permission.objects.all()
        admin_group.permissions.set(all_permissions)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully set up administrator permissions. Added {all_permissions.count()} permissions to Administrators group.'
            )
        ) 