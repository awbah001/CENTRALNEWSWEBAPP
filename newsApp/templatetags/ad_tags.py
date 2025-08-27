from django import template
from django.utils.safestring import mark_safe
from django.utils import timezone
from newsApp import models

register = template.Library()

@register.simple_tag
def display_ad(position, category=None, limit=1):
    """Display ads for a specific position"""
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
    
    ads = ads.order_by('-priority', '-date_created')[:limit]
    
    if not ads:
        return ''
    
    html = ''
    for ad in ads:
        html += f'''
        <div class="ad-container ad-{ad.ad_type}" data-ad-id="{ad.id}">
            <div class="ad-content">
                <a href="/ad/click/{ad.id}/" class="ad-link" target="_blank" rel="noopener">
        '''
        
        if ad.video:
            html += f'''
                    <video class="ad-video" autoplay muted loop>
                        <source src="{ad.video.url}" type="video/mp4">
                        Your browser does not support the video tag.
                    </video>
            '''
        elif ad.image:
            html += f'<img src="{ad.image.url}" alt="{ad.title}" class="ad-image">'
        
        if ad.title:
            html += f'<div class="ad-title">{ad.title}</div>'
        
        if ad.description:
            html += f'<div class="ad-description">{ad.description}</div>'
        
        html += '''
                </a>
                <div class="ad-label">Advertisement</div>
            </div>
        </div>
        '''
    
    return mark_safe(html)

@register.simple_tag
def ad_impression_tracking():
    """Generate JavaScript for ad impression tracking"""
    return mark_safe('''
    <script>
    document.addEventListener('DOMContentLoaded', function() {
        // Track ad impressions when they come into view
        const adContainers = document.querySelectorAll('.ad-container');
        const observer = new IntersectionObserver(function(entries) {
            entries.forEach(function(entry) {
                if (entry.isIntersecting) {
                    const adId = entry.target.dataset.adId;
                    if (adId) {
                        // Track impression
                        fetch('/ad/impression/' + adId + '/', {
                            method: 'POST',
                            headers: {
                                'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
                            }
                        });
                    }
                }
            });
        });
        
        adContainers.forEach(function(container) {
            observer.observe(container);
        });
    });
    </script>
    ''') 