from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home-page'),
    path('search/', views.search_posts, name='search-posts'),
    path('login/', views.login_user, name='login'),
    path('register/', views.register_user, name='register'),
    path('logout/', views.logoutuser, name='logout'),
    path('profile/', views.profile, name='profile-page'),
    path('profile/update/', views.update_profile, name='update-profile'),
    path('profile/update-password/', views.update_password, name='update-password'),
    path('posts/', views.list_posts, name='list-posts'),
    path('post/new/', views.manage_post, name='new-post'),
    path('post/<int:pk>/edit/', views.manage_post, name='edit-post'),
    path('post/<int:pk>/delete/', views.delete_post, name='delete-post'),
    path('post/<int:pk>/<slug:slug>/', views.view_post, name='view-post'),
    path('category/<slug:slug>/', views.category_posts, name='category-posts'),
    path('comment/<int:pk>/delete/', views.delete_comment, name='delete-comment'),
    path('contact/', views.contact, name='contact'),
    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter-subscribe'),
    path('bookmark/<int:pk>/', views.toggle_bookmark, name='toggle-bookmark'),
    path('about/', views.about_us, name='about'),
    
    # Admin Dashboard
    path('admin-dashboard/', views.admin_dashboard, name='admin-dashboard'),
    path('dashboard/toggle-user/<int:user_id>/', views.toggle_user_status, name='toggle-user-status'),
    path('dashboard/reset-password/<int:user_id>/', views.reset_user_password, name='reset-user-password'),
    path('dashboard/make-editor/<int:user_id>/', views.make_editor, name='make-editor'),
    path('dashboard/remove-editor/<int:user_id>/', views.remove_editor, name='remove-editor'),
    path('dashboard/add-editor/', views.add_editor, name='add-editor'),
    
    # Advertisement System
    path('ad/impression/<int:ad_id>/', views.track_ad_impression, name='track-ad-impression'),
    path('ad/click/<int:ad_id>/', views.track_ad_click, name='track-ad-click'),
    path('ad-analytics/', views.ad_analytics, name='ad-analytics'),
    
    # AJAX endpoints
    path('ajax/like-post/', views.ajax_like_post, name='ajax-like-post'),
    path('ajax/share-post/', views.ajax_share_post, name='ajax-share-post'),
    
    # API endpoints
    path('api/posts/', views.api_posts, name='api-posts'),
    path('api/posts/<int:pk>/', views.api_post_detail, name='api-post-detail'),
    path('api/categories/', views.api_categories, name='api-categories'),
    
    # Form submissions
    path('save-post/', views.save_post, name='save-post'),
    path('save-comment/', views.save_comment, name='save-comment'),
]