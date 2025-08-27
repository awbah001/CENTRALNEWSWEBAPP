#!/usr/bin/env python
"""
Test script to verify video functionality
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_news.settings')
django.setup()

from newsApp.models import Post, Category, User

def test_video_functionality():
    print("Testing Video Functionality...")
    
    # Check if we have any posts
    posts = Post.objects.all()
    print(f"Total posts: {posts.count()}")
    
    # Check video-related fields
    for post in posts:
        print(f"\nPost: {post.title}")
        print(f"  Has video: {post.has_video()}")
        print(f"  Video type: {post.get_video_type()}")
        print(f"  Is video post: {post.is_video_post}")
        if post.video_file:
            print(f"  Video file: {post.video_file}")
        if post.video_url:
            print(f"  Video URL: {post.video_url}")
    
    # Test video URL parsing
    test_urls = [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQ",
        "https://vimeo.com/123456789",
        "https://example.com/video.mp4"
    ]
    
    print("\nTesting URL parsing:")
    for url in test_urls:
        if 'youtube.com' in url or 'youtu.be' in url:
            if 'youtube.com/watch?v=' in url:
                video_id = url[32:]
            elif 'youtu.be/' in url:
                video_id = url[17:]
            else:
                video_id = None
            print(f"  YouTube URL: {url} -> ID: {video_id}")
        elif 'vimeo.com' in url:
            video_id = url[18:] if 'vimeo.com/' in url else None
            print(f"  Vimeo URL: {url} -> ID: {video_id}")
        else:
            print(f"  Generic URL: {url}")

if __name__ == "__main__":
    test_video_functionality() 