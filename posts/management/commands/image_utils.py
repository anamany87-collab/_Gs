import re
import requests
from django.core.files.base import ContentFile
from urllib.parse import urlparse
import os


def extract_image_url(entry):
    """
    Try, in order of reliability, to find an image URL on a feedparser entry.
    Returns None if nothing usable is found.
    """
    media_content = getattr(entry, "media_content", None)
    if media_content:
        for m in media_content:
            url = m.get("url")
            if url:
                return url

    media_thumbnail = getattr(entry, "media_thumbnail", None)
    if media_thumbnail:
        for m in media_thumbnail:
            url = m.get("url")
            if url:
                return url

    for enc in getattr(entry, "enclosures", []) or []:
        enc_type = enc.get("type", "")
        if enc_type.startswith("image/"):
            url = enc.get("href") or enc.get("url")
            if url:
                return url

    for link in getattr(entry, "links", []) or []:
        if link.get("rel") == "enclosure" and link.get("type", "").startswith("image/"):
            if link.get("href"):
                return link["href"]

    html_blob = ""
    content_list = getattr(entry, "content", None)
    if content_list:
        html_blob = content_list[0].get("value", "")
    if not html_blob:
        html_blob = getattr(entry, "summary", "") or ""

    match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', html_blob)
    if match:
        return match.group(1)

    return None


def fetch_og_image(article_url, timeout=8):
    """
    Fallback: fetch the article page and pull its og:image meta tag.
    Used when the RSS entry itself carries no image data.
    """
    if not article_url:
        return None

    try:
        response = requests.get(
            article_url,
            timeout=timeout,
            headers={"User-Agent": "Mozilla/5.0 (compatible; NewsImporter/1.0)"},
        )
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"    og:image fetch failed for {article_url}: {e}")
        return None

    html_head = response.text[:50000]

    match = re.search(
        r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)["\']',
        html_head,
    )
    if not match:
        match = re.search(
            r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
            html_head,
        )

    return match.group(1) if match else None


def attach_image_from_url(post, image_url, timeout=10):
    """
    Downloads image_url and saves it onto post.image.
    """
    if not image_url:
        return

    try:
        response = requests.get(
            image_url,
            timeout=timeout,
            headers={"User-Agent": "Mozilla/5.0 (compatible; NewsImporter/1.0)"},
        )
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"    image download failed for {image_url}: {e}")
        return

    content_type = response.headers.get("Content-Type", "")
    if not content_type.startswith("image/"):
        print(f"    not an image ({content_type}) for {image_url}")
        return

    parsed_path = urlparse(image_url).path
    filename = os.path.basename(parsed_path) or f"post_{post.pk or 'new'}.jpg"
    if "." not in filename:
        filename += ".jpg"

    post.image.save(filename, ContentFile(response.content), save=True)


def get_entry_image(entry, article_url):
    """
    Convenience wrapper: try the RSS entry first, then fall back to
    scraping the article page's og:image.
    """
    return extract_image_url(entry) or fetch_og_image(article_url)