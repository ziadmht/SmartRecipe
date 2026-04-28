from django import template
import re

register = template.Library()

@register.filter
def youtube_embed_url(url):
    """
    Convertit une URL YouTube en URL embed
    Supporte les formats:
    - https://www.youtube.com/watch?v=ID
    - https://youtu.be/ID
    """
    if not url:
        return ''
    
    # Format: https://www.youtube.com/watch?v=ID
    if 'youtube.com/watch' in url:
        match = re.search(r'v=([a-zA-Z0-9_-]+)', url)
        if match:
            return f"https://www.youtube.com/embed/{match.group(1)}"
    
    # Format: https://youtu.be/ID
    elif 'youtu.be' in url:
        match = re.search(r'youtu\.be/([a-zA-Z0-9_-]+)', url)
        if match:
            return f"https://www.youtube.com/embed/{match.group(1)}"
    
    # Format: https://www.youtube.com/embed/ID (déjà embed)
    elif 'youtube.com/embed' in url:
        return url
    
    return url

@register.filter
def vimeo_embed_url(url):
    """
    Convertit une URL Vimeo en URL embed
    """
    if not url:
        return ''
    
    # Extraction de l'ID Vimeo
    match = re.search(r'vimeo\.com/(\d+)', url)
    if match:
        return f"https://player.vimeo.com/video/{match.group(1)}"
    
    return url

@register.filter
def multiply(value, arg):
    """Multiplie la valeur par l'argument"""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0
