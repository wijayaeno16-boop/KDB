import re
from django import template

register = template.Library()


@register.filter
def get_video_info(url):
    if not url:
        return {"platform": "unknown", "embed_url": "", "thumbnail": "", "label": "Buka Video"}

    url_str = str(url).strip()

    # Deteksi URL Instagram (/p/, /reel/, /reels/, /tv/)
    ig_match = re.search(r"instagram\.com/(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)", url_str)
    if ig_match:
        shortcode = ig_match.group(1)
        return {
            "platform": "instagram",
            "embed_url": f"https://www.instagram.com/p/{shortcode}/embed/",
            "thumbnail": "",
            "label": "Tonton di Instagram",
        }

    # Deteksi URL YouTube (watch?v=, youtu.be/, shorts/, embed/)
    yt_match = re.search(
        r"(?:youtube\.com/(?:watch\?v=|embed/|shorts/)|youtu\.be/)([A-Za-z0-9_-]{11})",
        url_str,
    )
    if yt_match:
        video_id = yt_match.group(1)
        return {
            "platform": "youtube",
            "embed_url": f"https://www.youtube.com/embed/{video_id}",
            "thumbnail": f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg",
            "label": "Tonton di YouTube",
        }

    return {"platform": "unknown", "embed_url": url_str, "thumbnail": "", "label": "Buka Link"}