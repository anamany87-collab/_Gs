# posts/tasks.py
import feedparser
from django.utils import timezone
from posts.models import Gs_Post
from posts.management.commands.image_utils import (
    get_entry_image,
    attach_image_from_url,
)


def import_news_from_rss():
    """This function imports news from RSS feeds"""
    feeds = [
        "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml",
        "https://feeds.bbci.co.uk/news/rss.xml",
        "https://www.aljazeera.com/xml/rss/all.xml",
    ]
    created = 0
    with_images = 0

    for url in feeds:
        feed = feedparser.parse(url)
        for entry in feed.entries:
            link = entry.get('link', '')
            if not link or Gs_Post.objects.filter(source_url=link).exists():
                continue

            summary = entry.get('summary', '') or entry.get('description', '')

            post = Gs_Post.objects.create(
                title=entry.get('title', '')[:255],
                content=summary,
                summary=summary[:200] + "..." if len(summary) > 200 else summary,
                source_name=feed.feed.get('title', 'Unknown Source'),
                source_url=link,
                published_at=entry.get('published_parsed') and
                             timezone.make_aware(timezone.datetime(*entry.published_parsed[:6])),
                category="General",
                is_active=True,
            )
            created += 1

            image_url = get_entry_image(entry, link)
            if image_url:
                attach_image_from_url(post, image_url)
                post.refresh_from_db()
                if post.image:
                    with_images += 1

    print(f"News import completed. New articles added: {created} | With images: {with_images}")