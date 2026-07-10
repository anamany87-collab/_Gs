
import feedparser
from django.utils import timezone
from posts.models import Gs_Post

feeds = [
    "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml",
    "https://feeds.bbci.co.uk/news/rss.xml",
    "https://www.aljazeera.com/xml/rss/all.xml",
]

total_created = 0

for url in feeds:
    print(f"\n=== Fetching: {url} ===")
    feed = feedparser.parse(url)

    for entry in feed.entries:
        link = entry.get('link') or entry.get('id') or ''
        if not link:
            continue
        if Gs_Post.objects.filter(source_url=link).exists():
            continue

        # === Try to get image from RSS ===
        image_url = ''
        
        # Method 1: media_content
        if 'media_content' in entry:
            image_url = entry.media_content[0].get('url', '')
        
        # Method 2: enclosures
        if not image_url and 'enclosures' in entry:
            image_url = entry.enclosures[0].get('url', '')

        Gs_Post.objects.create(
            title=entry.get('title', '')[:255],
            content=entry.get('summary', ''),
            source_name=feed.feed.get('title', 'Unknown'),
            source_url=link,
            published_at=timezone.now(),
            category="General",
            is_active=True,
            # We can't directly save image from URL here easily,
            # so we'll leave image blank for now
        )
        total_created += 1

print(f"\n✅ Total articles imported: {total_created}")
