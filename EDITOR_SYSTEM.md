# Editor System Documentation

## Overview
The Central University News system now includes an editor role with restricted permissions compared to super administrators. This allows for better content management while maintaining security.

## User Roles

### 1. Super Administrator (Superuser)
- **Full access** to all system functions
- Can manage all users, posts, categories, and settings
- Can create, edit, and delete any content
- Can manage editor permissions

### 2. Editor
- **Restricted access** with specific permissions
- Can manage posts (create, edit, view) but **cannot delete** them
- Can manage comments (approve, disapprove, delete)
- Can manage newsletter subscriptions
- Can view and edit categories but **cannot create or delete** them
- Can view and edit site settings but **cannot create or delete** them
- **Cannot** manage user accounts or system settings

### 3. Regular User
- Can create and manage their own posts
- Can comment on posts
- Can bookmark posts
- No administrative access

## Editor Permissions

### ✅ What Editors Can Do:
- **Posts**: Create, edit, view, publish/unpublish, feature/unfeature
- **Comments**: Approve, disapprove, delete
- **Newsletter**: Manage subscriptions
- **Categories**: View and edit existing categories
- **Site Settings**: View and edit site configuration

### ❌ What Editors Cannot Do:
- **Delete posts** (only superusers can delete posts)
- **Create or delete categories** (only superusers can manage category structure)
- **Create or delete site settings** (only superusers can manage site settings)
- **Manage user accounts** (activate/deactivate users, reset passwords)
- **Manage editor permissions** (make/remove editors)
- **Access system administration**

## How to Add an Editor

### Method 1: Through Admin Dashboard
1. Log in as a super administrator
2. Go to Admin Dashboard (`/admin-dashboard/`)
3. Click "Add Editor" button
4. Fill in the user details (username, email, name, password)
5. Click "Add Editor"

### Method 2: Through Django Admin
1. Log in to Django Admin (`/admin/`)
2. Go to Users section
3. Select existing users
4. Use "Make selected users editors" action
5. Or manually add users to the "Editors" group

### Method 3: Using Management Command
```bash
python manage.py setup_editor_permissions
```

## Managing Editors

### Make a User an Editor:
- **Admin Dashboard**: Use "Make Editor" button
- **Django Admin**: Add user to "Editors" group

### Remove Editor Status:
- **Admin Dashboard**: Use "Remove Editor" button
- **Django Admin**: Remove user from "Editors" group

### Editor Statistics:
- View editor count in Admin Dashboard
- Monitor editor activity through post management

## Security Features

1. **Permission-based Access**: Editors can only access what they're explicitly allowed to
2. **No User Management**: Editors cannot manage other users
3. **No System Settings**: Editors cannot modify core system settings
4. **Audit Trail**: All editor actions are logged in the system
5. **Superuser Protection**: Superusers cannot be modified by editors

## Best Practices

1. **Regular Review**: Periodically review editor permissions
2. **Training**: Ensure editors understand their limitations
3. **Backup**: Regular backups of content and user data
4. **Monitoring**: Monitor editor activity for unusual patterns
5. **Documentation**: Keep track of who has editor access

## Technical Implementation

### Groups and Permissions:
- **Editors Group**: Contains all editor users
- **Custom Permissions**: Specific permissions for each model
- **Admin Restrictions**: Custom admin classes with permission checks

### Files Modified:
- `newsApp/admin.py`: Custom admin classes with permission restrictions
- `newsApp/views.py`: Editor management views
- `newsApp/urls.py`: Editor management URLs
- `newsApp/templates/admin_dashboard.html`: Editor management interface
- `newsApp/management/commands/setup_editor_permissions.py`: Permission setup

### Database Changes:
- New user groups created automatically
- Permissions assigned to groups
- No schema changes required

## Troubleshooting

### Common Issues:
1. **Editor can't access admin**: Ensure user is in "Editors" group and has `is_staff=True`
2. **Permission denied errors**: Check if user has correct group membership
3. **Missing admin actions**: Some actions are restricted based on user role

### Commands:
```bash
# Setup editor permissions
python manage.py setup_editor_permissions

# Check user groups
python manage.py shell -c "from django.contrib.auth.models import User, Group; print([u.username for u in User.objects.filter(groups__name='Editors')])"

# Reset editor permissions
python manage.py shell -c "from django.contrib.auth.models import Group; Group.objects.filter(name='Editors').delete()"
``` 