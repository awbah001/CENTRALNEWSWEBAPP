from django import template
import re

register = template.Library()

@register.filter
def get_youtube_id(url):
    """Extract YouTube video ID from URL"""
    if not url:
        return None
    
    # YouTube patterns
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)',
        r'youtube\.com\/watch\?.*v=([^&\n?#]+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

@register.filter
def get_vimeo_id(url):
    """Extract Vimeo video ID from URL"""
    if not url:
        return None
    
    # Vimeo patterns
    patterns = [
        r'vimeo\.com\/(\d+)',
        r'player\.vimeo\.com\/video\/(\d+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

@register.filter
def is_youtube_url(url):
    """Check if URL is a YouTube URL"""
    if not url:
        return False
    return 'youtube.com' in url or 'youtu.be' in url

@register.filter
def is_vimeo_url(url):
    """Check if URL is a Vimeo URL"""
    if not url:
        return False
    return 'vimeo.com' in url 