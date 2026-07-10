import re


def extract_image_url(entry):
    """
    Try, in order of reliability, to find an image URL on a feedparser entry.
    Returns None if nothing usable is found.
    """

    # 1. media:content (most common for news feeds, e.g. Al Jazeera, BBC)
    media_content = getattr(entry, "media_content", None)
    if media_content:
        for m in media_content:
            url = m.get("url")
            if url:
                return url

    # 2. media:thumbnail
    media_thumbnail = getattr(entry, "media_thumbnail", None)
    if media_thumbnail:
        for m in media_thumbnail:
            url = m.get("url")
            if url:
                return url

    # 3. enclosures (podcasts use these too, so check the type)
    for enc in getattr(entry, "enclosures", []) or []:
        enc_type = enc.get("type", "")
        if enc_type.startswith("image/"):
            url = enc.get("href") or enc.get("url")
            if url:
                return url

    # 4. links array with rel="enclosure"
    for link in getattr(entry, "links", []) or []:
        if link.get("rel") == "enclosure" and link.get("type", "").startswith("image/"):
            if link.get("href"):
                return link["href"]

    # 5. first <img> tag inside content:encoded or summary/description HTML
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