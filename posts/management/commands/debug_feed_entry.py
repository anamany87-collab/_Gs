import feedparser
from django.core.management.base import BaseCommand
from django.utils import timezone
from posts.models import Gs_Post
from .extract_images import extract_image_url
from .save_images import attach_image_from_url
from .fetch_og_image import fetch_og_image


class Command(BaseCommand):
    help = 'Import news articles from RSS feeds'

    def add_arguments(self, parser):
        parser.add_argument(
            '--feeds',
            nargs='+',
            type=str,
            help='List of RSS feed URLs',
        )

    def handle(self, *args, **options):
        # Default RSS feeds (you can change these)
        default_feeds = [
            "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml",
            "https://feeds.bbci.co.uk/news/rss.xml",
            "https://www.aljazeera.com/xml/rss/all.xml",
            "https://rss.cnn.com/rss/edition.rss",
        ]

        feeds = options['feeds'] or default_feeds

        total_created = 0
        total_skipped = 0
        total_images = 0

        for feed_url in feeds:
            self.stdout.write(f"Fetching: {feed_url}")
            feed = feedparser.parse(feed_url)

            for entry in feed.entries:
                title = entry.get('title', '')[:255]
                link = entry.get('link', '')
                summary = entry.get('summary', '') or entry.get('description', '')

                # Skip if we already have this article
                if Gs_Post.objects.filter(source_url=link).exists():
                    total_skipped += 1
                    continue

                # Create the post
                post = Gs_Post.objects.create(
                    title=title,
                    content=summary,
                    summary=summary[:200] + "..." if len(summary) > 200 else summary,
                    source_name=feed.feed.get('title', 'Unknown Source'),
                    source_url=link,
                    published_at=entry.get('published_parsed') and 
                                 timezone.make_aware(timezone.datetime(*entry.published_parsed[:6])),
                    category="General",           # You can improve this later
                    is_active=True,
                )
                total_created += 1

                # Grab whatever image the feed entry offers and attach it
                image_url = extract_image_url(entry)
                if not image_url:
                    # RSS entry had nothing — try the article page's og:image
                    image_url = fetch_og_image(link)

                if not image_url:
                    self.stdout.write(f"  no image found (RSS or og:image): {title[:60]}")
                else:
                    attach_image_from_url(post, image_url)
                    post.refresh_from_db()
                    if post.image:
                        total_images += 1
                    else:
                        self.stdout.write(f"  found URL but download/save failed: {image_url}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Created: {total_created} | Skipped (duplicates): {total_skipped} | With images: {total_images}"
            )
        )