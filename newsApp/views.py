from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse, HttpResponseRedirect
from django.contrib import messages
from django.contrib.auth.models import User, Group
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime, timedelta
import json
from django.urls import reverse

from newsApp import models, forms
from newsApp.models import Post, Bookmark

def context_data():
    # Get the latest 5 published posts
    latest_news = models.Post.objects.filter(status=1).order_by('-date_created')[:5]
    
    context = {
        'site_name': 'Central University News',
        'page': 'home',
        'page_title': 'Central University News',
        'categories': models.Category.objects.filter(status=1).all(),
        'site_settings': models.SiteSettings.get_settings(),
        'related_news': latest_news,
    }
    return context

# Create your views here.
def home(request):
    context = context_data()
    posts = models.Post.objects.filter(status=1).order_by('-date_created').all()

    # Featured post: the most recent or featured
    featured_post = posts.first() if posts else None
    news_list = posts[1:13] if posts.count() > 1 else []

    # Bookmarked post IDs for the logged-in user
    bookmarked_ids = set()
    if request.user.is_authenticated:
        bookmarked_ids = set(models.Bookmark.objects.filter(user=request.user, post__in=posts).values_list('post_id', flat=True))

    context['page'] = 'home'
    context['page_title'] = 'Home'
    context['featured_post'] = featured_post
    context['news_list'] = news_list
    context['bookmarked_ids'] = bookmarked_ids
    context['active_category'] = None  # No category selected on home page
    return render(request, 'home.html', context)

def search_posts(request):
    context = context_data()
    search_form = forms.SearchForm(request.GET)
    posts = models.Post.objects.filter(status=1)

    if search_form.is_valid():
        q = search_form.cleaned_data.get('q')
        category = search_form.cleaned_data.get('category')
        date_from = search_form.cleaned_data.get('date_from')
        date_to = search_form.cleaned_data.get('date_to')

        if q:
            posts = models.Post.search(q)

        if category:
            posts = posts.filter(category=category)

        if date_from:
            posts = posts.filter(date_created__gte=date_from)

        if date_to:
            posts = posts.filter(date_created__lte=date_to)

    # Pagination
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Bookmarked post IDs for the logged-in user
    bookmarked_ids = set()
    if request.user.is_authenticated:
        bookmarked_ids = set(models.Bookmark.objects.filter(user=request.user, post__in=posts).values_list('post_id', flat=True))

    context['page'] = 'search'
    context['page_title'] = 'Search Results'
    context['search_form'] = search_form
    context['page_obj'] = page_obj
    context['query'] = request.GET.get('q', '')
    context['active_category'] = None  # No category selected on search page
    context['bookmarked_ids'] = bookmarked_ids

    return render(request, 'search_results.html', context)

#login
def login_user(request):
    if request.method == 'GET':
        context = context_data()
        context['page_title'] = 'Login'
        return render(request, 'login.html', context)
    
    logout(request)
    resp = {"status":'failed','msg':''}
    
    if request.POST:
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        if not username or not password:
            resp['msg'] = "Please enter both username and password"
        else:
            user = authenticate(username=username, password=password)
            
            if user is not None:
                if user.is_active:
                    login(request, user)
                    resp['status'] = 'success'
                    resp['msg'] = 'Login successful!'
                    resp['redirect_url'] = reverse('home-page')
                else:
                    resp['msg'] = "Your account is not active. Please contact support."
            else:
                resp['msg'] = "Invalid username or password. Please try again."
    else:
        resp['msg'] = "No data received"
    
    return HttpResponse(json.dumps(resp), content_type='application/json')

def register_user(request):
    context = context_data()
    context['page_title'] = 'Register'

    if request.method == 'POST':
        form = forms.UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True  # Allow immediate login for now
            user.save()

            # Send welcome email
            try:
                send_mail(
                    'Welcome to Central University News',
                    f'Thank you for registering, {user.first_name}! Your account is now active and you can log in immediately.',
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                )
                messages.success(request, "Registration successful! You can now log in with your credentials.")
            except Exception as e:
                messages.success(request, "Registration successful! You can now log in with your credentials.")

            return redirect('login')
    else:
        form = forms.UserRegistrationForm()

    context['form'] = form
    return render(request, 'register.html', context)

#Logout
def logoutuser(request):
    logout(request)
    return redirect('/')

@login_required
def update_profile(request):
    context = context_data()
    context['page_title'] = 'Update Profile'
    user = User.objects.get(id = request.user.id)
    if not request.method == 'POST':
        form = forms.UpdateProfile(instance=user)
        context['form'] = form
        print(form)
    else:
        form = forms.UpdateProfile(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile has been updated")
            return redirect("profile-page")
        else:
            context['form'] = form
            
    return render(request, 'update_profile.html',context)

@login_required
def update_password(request):
    context = context_data()
    context['page_title'] = "Update Password"
    if request.method == 'POST':
        form = forms.UpdatePasswords(user = request.user, data= request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,"Your Account Password has been updated successfully")
            update_session_auth_hash(request, form.user)
            return redirect("profile-page")
        else:
            context['form'] = form
    else:
        form = forms.UpdatePasswords(request.POST)
        context['form'] = form
    return render(request,'update_password.html',context)

@login_required
def profile(request):
    context = context_data()
    context['page'] = 'profile'
    context['page_title'] = "Profile"
    context['user_posts'] = models.Post.objects.filter(user=request.user).order_by('-date_created')[:5]
    context['user_comments'] = models.Comment.objects.filter(email=request.user.email).order_by('-date_created')[:5]
    
    # Get user profile
    try:
        context['user_profile'] = request.user.profile
    except:
        # Create profile if it doesn't exist
        from .models import UserProfile
        UserProfile.objects.create(user=request.user)
        context['user_profile'] = request.user.profile
    
    return render(request,'profile.html', context)

@login_required
def manage_post(request, pk = None):
    context = context_data()
    if not pk is None:
        context['page']='edit_post'
        context['page_title']='Edit Post'
        context['post']=models.Post.objects.get(id=pk)
    else:
        context['page']='new_post'
        context['page_title']='New Post'
        context['post']={}

    return render(request, 'create_post.html',context)

@login_required
def save_post(request):
    resp={'status':'failed', 'msg':'','id':None}
    if request.method == 'POST':
        if request.POST['id'] == '':
            form = forms.savePost(request.POST, request.FILES)
        else:
            post = models.Post.objects.get(id=request.POST['id'])
            form = forms.savePost(request.POST, request.FILES, instance= post)
    
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            form.save_m2m()  # Save many-to-many relationships (tags)

            if request.POST['id'] == '':
                postID = post.id
            else:
                postID = request.POST['id']
            resp['id'] = postID
            resp['status'] = 'success'
            messages.success(request, "Post has been saved successfully.")
        else:
            print("Form errors:", form.errors)  # Debug print for errors
            for field in form:
                for error in field.errors:
                    if not resp['msg'] == '':
                        resp['msg'] += str('<br />')
                    resp['msg'] += str(f"[{field.label}] {error}")

    else:
        resp['msg'] = "Request has no data sent."
    return HttpResponse(json.dumps(resp), content_type="application/json")

def view_post(request, pk=None, slug=None):
    context = context_data()
    post = get_object_or_404(models.Post, id=pk, status=1)

    # Increment view count
    post.increment_view_count()

    context['page'] = 'post'
    context['page_title'] = post.title
    context['post'] = post
    context['latest'] = models.Post.objects.exclude(id=pk).filter(status=1).order_by('-date_created').all()[:1]
    context['comments'] = models.Comment.objects.filter(post=post, approved=True).all()
    context['related_posts'] = post.get_related_posts(limit=5)
    context['actions'] = False
    if request.user.is_superuser or request.user.id == post.user.id:
        context['actions'] = True
    return render(request, 'single_post.html', context)

def save_comment(request):
    resp={'status':'failed', 'msg':'','id':None}
    if request.method == 'POST':
        if request.POST['id'] == '':
            form = forms.saveComment(request.POST)
        else:
            comment = models.Comment.objects.get(id=request.POST['id'])
            form = forms.saveComment(request.POST, instance= comment)
    
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post_id = request.POST.get('post_id')
            comment.approved = False  # Require approval
            comment.save()

            if request.POST['id'] == '':
                commentID = comment.id
            else:
                commentID = request.POST['id']
            resp['id'] = commentID
            resp['status'] = 'success'
            messages.success(request, "Comment has been submitted and is awaiting approval.")
        else:
            for field in form:
                for error in field.errors:
                    if not resp['msg'] == '':
                        resp['msg'] += str('<br />')
                    resp['msg'] += str(f"[{field.label}] {error}")

    else:
        resp['msg'] = "Request has no data sent."
    return HttpResponse(json.dumps(resp), content_type="application/json")

@login_required
def list_posts(request):
    context = context_data()
    context['page'] = 'all_post'
    context['page_title'] = 'All Posts'
    if request.user.is_superuser:
        posts = models.Post.objects.order_by('-date_created').all()
    else:
        posts = models.Post.objects.filter(user=request.user).all()

    # Pagination
    paginator = Paginator(posts, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context['page_obj'] = page_obj
    context['latest'] = models.Post.objects.filter(status = 1).order_by('-date_created').all()[:10]
    return render(request, 'posts.html', context)

def category_posts(request, slug=None):
    context = context_data()
    category = get_object_or_404(models.Category, slug=slug, status=1)
    posts = models.Post.objects.filter(category=category, status=1).order_by('-date_created')

    # Pagination
    paginator = Paginator(posts, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Bookmarked post IDs for the logged-in user
    bookmarked_ids = set()
    if request.user.is_authenticated:
        bookmarked_ids = set(models.Bookmark.objects.filter(user=request.user, post__in=posts).values_list('post_id', flat=True))

    context['page'] = 'category'
    context['page_title'] = f'{category.name} - News'
    context['category'] = category
    context['page_obj'] = page_obj
    context['active_category'] = slug  # Add this for sidebar highlighting
    context['latest'] = models.Post.objects.filter(status=1).order_by('-date_created').all()[:10]
    context['bookmarked_ids'] = bookmarked_ids
    return render(request, 'category.html', context)

@login_required
def delete_post(request, pk = None):
    context = context_data()
    context['page_title'] = "Delete Post"
    if pk is None:
        redirect("list-posts")
    post = models.Post.objects.get(id = pk)
    if request.POST:
        post.delete()
        messages.success(request, "Post has been deleted successfully.")
        return redirect("list-posts")
    context['post'] = post
    return render(request, 'delete_post.html', context)

@login_required
def delete_comment(request, pk = None):
    context = context_data()
    context['page_title'] = "Delete Comment"
    if pk is None:
        redirect("list-posts")
    comment = models.Comment.objects.get(id = pk)
    if request.POST:
        comment.delete()
        messages.success(request, "Comment has been deleted successfully.")
        return redirect("view-post", pk=comment.post.id)
    context['comment'] = comment
    return render(request, 'delete_comment.html', context)

def newsletter_subscribe(request):
    if request.method == 'POST':
        form = forms.NewsletterSubscriptionForm(request.POST)
        if form.is_valid():
            newsletter = form.save()
            messages.success(request, "Thank you for subscribing to our newsletter!")
        else:
            messages.error(request, "There was an error with your subscription.")
    return redirect(request.META.get('HTTP_REFERER', '/'))

def contact(request):
    context = context_data()
    context['page_title'] = 'Contact Us'

    if request.method == 'POST':
        form = forms.ContactForm(request.POST)
        if form.is_valid():
            # Save to database
            try:
                contact_message = models.Contact.objects.create(
                    name=form.cleaned_data['name'],
                    email=form.cleaned_data['email'],
                    subject=form.cleaned_data['subject'],
                    message=form.cleaned_data['message'],
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')
                )
                
                # Also send email notification
                try:
                    send_mail(
                        f'Contact Form: {form.cleaned_data["subject"]}',
                        f'From: {form.cleaned_data["name"]} ({form.cleaned_data["email"]})\n\n{form.cleaned_data["message"]}',
                        settings.DEFAULT_FROM_EMAIL,
                        [settings.DEFAULT_FROM_EMAIL],
                        fail_silently=True,  # Don't fail if email doesn't send
                    )
                except Exception as e:
                    # Log email error but don't fail the form submission
                    print(f"Email sending failed: {e}")
                
                messages.success(request, "Thank you for your message! We'll get back to you soon.")
                return redirect('contact')
            except Exception as e:
                messages.error(request, "Sorry, there was an error saving your message. Please try again.")
    else:
        form = forms.ContactForm()

    context['form'] = form
    return render(request, 'contact.html', context)

# API Views
@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def api_posts(request):
    """API endpoint to get posts"""
    posts = models.Post.objects.filter(status=1).order_by('-date_created')

    # Filtering
    category = request.GET.get('category')
    if category:
        posts = posts.filter(category__slug=category)

    # Search
    search = request.GET.get('search')
    if search:
        posts = posts.search(search)

    # Pagination
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    data = {
        'count': paginator.count,
        'next': page_obj.has_next(),
        'previous': page_obj.has_previous(),
        'results': []
    }

    for post in page_obj:
        data['results'].append({
            'id': post.id,
            'title': post.title,
            'slug': post.slug,
            'short_description': post.short_description,
            'category': post.category.name,
            'author': post.user.username,
            'date_created': post.date_created,
            'view_count': post.view_count,
            'featured': post.featured,
            'url': request.build_absolute_uri(post.get_absolute_url())
        })

    return Response(data)

@api_view(['GET'])
@permission_classes([IsAuthenticatedOrReadOnly])
def api_post_detail(request, pk):
    """API endpoint to get a specific post"""
    try:
        post = models.Post.objects.get(id=pk, status=1)
        post.increment_view_count()

        data = {
            'id': post.id,
            'title': post.title,
            'slug': post.slug,
            'short_description': post.short_description,
            'content': post.content,
            'category': post.category.name,
            'author': post.user.username,
            'date_created': post.date_created,
            'view_count': post.view_count,
            'featured': post.featured,
            'tags': [tag.name for tag in post.tags.all()],
            'comments_count': post.get_comment_count(),
            'has_video': post.has_video(),
            'video_type': post.get_video_type(),
            'banner_url': request.build_absolute_uri(post.get_banner_url()) if post.get_banner_url() else None
        }

        return Response(data)
    except models.Post.DoesNotExist:
        return Response({'error': 'Post not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def api_categories(request):
    """API endpoint to get categories"""
    categories = models.Category.objects.filter(status=1)
    data = []

    for category in categories:
        data.append({
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
            'post_count': category.get_post_count(),
            'url': request.build_absolute_uri(category.get_absolute_url())
        })

    return Response(data)

# AJAX Views
@require_http_methods(["POST"])
@csrf_exempt
def ajax_like_post(request):
    """AJAX endpoint to like/unlike a post"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)

    try:
        data = json.loads(request.body)
        post_id = data.get('post_id')
        post = get_object_or_404(models.Post, id=post_id)

        # This is a simple implementation - you might want to create a Like model
        # For now, we'll just return success
        return JsonResponse({'success': True, 'message': 'Post liked!'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@require_http_methods(["POST"])
@csrf_exempt
def ajax_share_post(request):
    """AJAX endpoint to share a post"""
    try:
        data = json.loads(request.body)
        post_id = data.get('post_id')
        platform = data.get('platform')  # facebook, twitter, etc.
        post = get_object_or_404(models.Post, id=post_id)

        # Log the share (you might want to create a Share model)
        return JsonResponse({'success': True, 'message': f'Post shared on {platform}!'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@login_required
def toggle_bookmark(request, pk):
    post = get_object_or_404(Post, pk=pk)
    bookmark, created = Bookmark.objects.get_or_create(user=request.user, post=post)
    if not created:
        # Already bookmarked, so remove
        bookmark.delete()
        messages.info(request, 'Removed from your saved posts.')
    else:
        messages.success(request, 'Saved to your pocket!')
    return redirect(request.META.get('HTTP_REFERER', 'home-page'))

@login_required
def admin_dashboard(request):
    """Admin dashboard to view users and manage the system"""
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Admin privileges required.")
        return redirect('home-page')
    
    context = context_data()
    context['page_title'] = 'Admin Dashboard'
    
    # Get all users
    users = User.objects.all().order_by('-date_joined')
    
    # Get statistics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    inactive_users = User.objects.filter(is_active=False).count()
    superusers = User.objects.filter(is_superuser=True).count()
    
    # Get editor statistics
    editor_group = Group.objects.filter(name='Editors').first()
    editors = User.objects.filter(groups=editor_group).count() if editor_group else 0
    staff_users = User.objects.filter(is_staff=True, is_superuser=False).count()
    
    # Get recent posts
    recent_posts = models.Post.objects.all().order_by('-date_created')[:10]
    
    # Get recent comments
    recent_comments = models.Comment.objects.all().order_by('-date_created')[:10]
    
    # Get contact message statistics
    total_contacts = models.Contact.objects.count()
    new_contacts = models.Contact.objects.filter(status='new').count()
    recent_contacts = models.Contact.objects.all().order_by('-date_created')[:5]
    
    context.update({
        'users': users,
        'total_users': total_users,
        'active_users': active_users,
        'inactive_users': inactive_users,
        'superusers': superusers,
        'editors': editors,
        'staff_users': staff_users,
        'recent_posts': recent_posts,
        'recent_comments': recent_comments,
        'total_contacts': total_contacts,
        'new_contacts': new_contacts,
        'recent_contacts': recent_contacts,
    })
    
    return render(request, 'admin_dashboard.html', context)

@login_required
def toggle_user_status(request, user_id):
    """Toggle user active/inactive status"""
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Admin privileges required.")
        return redirect('home-page')
    
    try:
        user = User.objects.get(id=user_id)
        user.is_active = not user.is_active
        user.save()
        
        status = "activated" if user.is_active else "deactivated"
        messages.success(request, f"User {user.username} has been {status}.")
    except User.DoesNotExist:
        messages.error(request, "User not found.")
    
    return redirect('admin-dashboard')

@login_required
def reset_user_password(request, user_id):
    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to perform this action.")
        return redirect('admin-dashboard')
    
    try:
        user = User.objects.get(id=user_id)
        if user.is_superuser:
            messages.error(request, "Cannot reset password for superuser accounts.")
            return redirect('admin-dashboard')
        
        # Reset password to default
        user.set_password('central123')
        user.save()
        messages.success(request, f"Password for {user.username} has been reset to 'central123'")
    except User.DoesNotExist:
        messages.error(request, "User not found.")
    
    return redirect('admin-dashboard')

@login_required
def make_editor(request, user_id):
    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to perform this action.")
        return redirect('admin-dashboard')
    
    try:
        user = User.objects.get(id=user_id)
        if user.is_superuser:
            messages.error(request, "Cannot modify superuser accounts.")
            return redirect('admin-dashboard')
        
        # Get or create Editors group
        editor_group, created = Group.objects.get_or_create(name='Editors')
        user.groups.add(editor_group)
        user.is_staff = True
        user.save()
        
        messages.success(request, f"{user.username} has been made an editor.")
    except User.DoesNotExist:
        messages.error(request, "User not found.")
    
    return redirect('admin-dashboard')

@login_required
def remove_editor(request, user_id):
    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to perform this action.")
        return redirect('admin-dashboard')
    
    try:
        user = User.objects.get(id=user_id)
        if user.is_superuser:
            messages.error(request, "Cannot modify superuser accounts.")
            return redirect('admin-dashboard')
        
        # Remove from Editors group
        editor_group = Group.objects.filter(name='Editors').first()
        if editor_group:
            user.groups.remove(editor_group)
        
        # Only remove staff status if user is not in other staff groups
        if not user.groups.filter(name__in=['Editors', 'Administrators']).exists():
            user.is_staff = False
        user.save()
        
        messages.success(request, f"Editor privileges have been removed from {user.username}.")
    except User.DoesNotExist:
        messages.error(request, "User not found.")
    
    return redirect('admin-dashboard')

@login_required
def add_editor(request):
    if not request.user.is_superuser:
        messages.error(request, "You don't have permission to perform this action.")
        return redirect('admin-dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        # Validation
        if not all([username, email, first_name, last_name, password, confirm_password]):
            messages.error(request, "All fields are required.")
            return redirect('admin-dashboard')
        
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('admin-dashboard')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('admin-dashboard')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect('admin-dashboard')
        
        try:
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                password=password,
                is_staff=True
            )
            
            # Add to Editors group
            editor_group, created = Group.objects.get_or_create(name='Editors')
            user.groups.add(editor_group)
            
            messages.success(request, f"Editor {username} has been created successfully.")
        except Exception as e:
            messages.error(request, f"Error creating editor: {str(e)}")
    
    return redirect('admin-dashboard')

def about_us(request):
    context = context_data()
    context['page'] = 'about'
    context['page_title'] = 'About Us'
    return render(request, 'about.html', context)

def get_ads_for_position(position, category=None, limit=1):
    """Get active ads for a specific position and category"""
    ads = models.Advertisement.objects.filter(
        position=position,
        status='active',
        start_date__lte=timezone.now()
    ).exclude(
        end_date__lt=timezone.now()
    )
    
    # Filter by category if specified
    if category:
        ads = ads.filter(
            models.Q(target_all_categories=True) |
            models.Q(target_categories=category)
        )
    else:
        ads = ads.filter(target_all_categories=True)
    
    return ads.order_by('-priority', '-date_created')[:limit]

def track_ad_impression(request, ad_id):
    """Track ad impression"""
    try:
        ad = models.Advertisement.objects.get(id=ad_id)
        if ad.is_active():
            ad.increment_impression()
            
            # Log detailed impression
            models.AdImpression.objects.create(
                advertisement=ad,
                user=request.user if request.user.is_authenticated else None,
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                page_url=request.META.get('HTTP_REFERER', '')
            )
            
            return JsonResponse({'status': 'success'})
    except models.Advertisement.DoesNotExist:
        pass
    
    return JsonResponse({'status': 'error'}, status=404)

def track_ad_click(request, ad_id):
    """Track ad click"""
    try:
        ad = models.Advertisement.objects.get(id=ad_id)
        if ad.is_active():
            ad.increment_click()
            
            # Log detailed click
            models.AdClick.objects.create(
                advertisement=ad,
                user=request.user if request.user.is_authenticated else None,
                ip_address=request.META.get('REMOTE_ADDR'),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                referrer=request.META.get('HTTP_REFERER', '')
            )
            
            # Redirect to external URL
            if ad.external_url:
                return HttpResponseRedirect(ad.external_url)
            else:
                return JsonResponse({'status': 'success'})
    except models.Advertisement.DoesNotExist:
        pass
    
    return JsonResponse({'status': 'error'}, status=404)

@login_required
def ad_analytics(request):
    """Ad analytics dashboard"""
    if not request.user.is_staff:
        messages.error(request, "Access denied. Staff privileges required.")
        return redirect('home-page')
    
    context = context_data()
    context['page_title'] = 'Ad Analytics'
    
    # Get overall statistics
    total_ads = models.Advertisement.objects.count()
    active_ads = models.Advertisement.objects.filter(status='active').count()
    total_impressions = models.Advertisement.objects.aggregate(
        total=Sum('impressions')
    )['total'] or 0
    total_clicks = models.Advertisement.objects.aggregate(
        total=Sum('clicks')
    )['total'] or 0
    
    # Get top performing ads
    top_ads = models.Advertisement.objects.filter(
        impressions__gt=0
    ).order_by('-clicks', '-impressions')[:10]
    
    # Get recent activity
    recent_clicks = models.AdClick.objects.select_related('advertisement').order_by('-timestamp')[:20]
    recent_impressions = models.AdImpression.objects.select_related('advertisement').order_by('-timestamp')[:20]
    
    # Get daily statistics for the last 30 days
    from datetime import timedelta
    end_date = timezone.now()
    start_date = end_date - timedelta(days=30)
    
    daily_clicks = models.AdClick.objects.filter(
        timestamp__range=(start_date, end_date)
    ).extra(
        select={'day': 'date(timestamp)'}
    ).values('day').annotate(
        count=Count('id')
    ).order_by('day')
    
    daily_impressions = models.AdImpression.objects.filter(
        timestamp__range=(start_date, end_date)
    ).extra(
        select={'day': 'date(timestamp)'}
    ).values('day').annotate(
        count=Count('id')
    ).order_by('day')
    
    context.update({
        'total_ads': total_ads,
        'active_ads': active_ads,
        'total_impressions': total_impressions,
        'total_clicks': total_clicks,
        'overall_ctr': round((total_clicks / total_impressions * 100) if total_impressions > 0 else 0, 2),
        'top_ads': top_ads,
        'recent_clicks': recent_clicks,
        'recent_impressions': recent_impressions,
        'daily_clicks': list(daily_clicks),
        'daily_impressions': list(daily_impressions),
    })
    
    return render(request, 'ad_analytics.html', context)

