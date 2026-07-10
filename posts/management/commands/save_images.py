import requests
from django.core.files.base import ContentFile
from urllib.parse import urlparse
import os


def attach_image_from_url(post, image_url, timeout=10):
    """
    Downloads image_url and saves it onto post.image.
    Call this AFTER post.save() the first time so post already has a pk,
    or just before save() — ImageField.save(name, content, save=False) works either way.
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
        # Bad/broken image URL from the source feed — skip it, don't crash the import
        print(f"    image download failed for {image_url}: {e}")
        return

    content_type = response.headers.get("Content-Type", "")
    if not content_type.startswith("image/"):
        print(f"    not an image ({content_type}) for {image_url}")
        return

    # Build a filename from the URL, falling back to a generic one
    parsed_path = urlparse(image_url).path
    filename = os.path.basename(parsed_path) or f"post_{post.pk or 'new'}.jpg"
    if "." not in filename:
        filename += ".jpg"

    post.image.save(filename, ContentFile(response.content), save=True)