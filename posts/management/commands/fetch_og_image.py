import re
import requests


def fetch_og_image(article_url, timeout=8):
    """
    Fetches the article page and pulls the og:image meta tag.
    Used as a fallback when the RSS entry itself carries no image data.
    Returns None if the page can't be fetched or has no og:image.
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

    # Only look at the first ~50kb — og:image is always in <head>, no need to
    # parse/download the whole page
    html_head = response.text[:50000]

    # og:image tag can have content before or after property, handle both orders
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