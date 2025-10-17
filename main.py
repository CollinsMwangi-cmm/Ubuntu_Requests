import requests
import os
import hashlib
from urllib.parse import urlparse
from pathlib import Path

def get_filename_from_url(url: str) -> str:
    """Extracts a safe filename from the URL or generates one."""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    if not filename:
        filename = "downloaded_image.jpg"
    return filename

def get_file_hash(content: bytes) -> str:
    """Generates a hash for the file content to detect duplicates."""
    return hashlib.md5(content).hexdigest()

def download_image(url: str, folder: str = "Fetched_Images") -> None:
    """Download an image from a URL, handle errors gracefully."""
    try:
        # Create directory if it doesn't exist
        Path(folder).mkdir(parents=True, exist_ok=True)

        # Fetch the image
        headers = {"User-Agent": "UbuntuFetcher/1.0"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        # Check content type (only allow images)
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped (not an image): {url}")
            return

        # Extract filename
        filename = get_filename_from_url(url)
        filepath = os.path.join(folder, filename)

        # Prevent duplicate downloads by hashing
        new_hash = get_file_hash(response.content)
        for existing_file in Path(folder).iterdir():
            if existing_file.is_file():
                with open(existing_file, "rb") as f:
                    if get_file_hash(f.read()) == new_hash:
                        print(f"✗ Duplicate detected, skipping: {filename}")
                        return

        # Save the image
        with open(filepath, "wb") as f:
            f.write(response.content)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ An error occurred: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    urls = input("Please enter image URLs (separate with spaces): ").split()

    if not urls:
        print("✗ No URLs provided.")
        return

    for url in urls:
        download_image(url)

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
