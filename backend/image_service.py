
import hashlib
import imagehash

from PIL import Image, UnidentifiedImageError
from pathlib import Path


# Allowed image formats
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


# 1. Validate image
def validate_image(image_path):

    try:
        with Image.open(image_path) as img:

            img.verify()

        with Image.open(image_path) as img:

            if img.format not in ALLOWED_FORMATS:
                raise ValueError("Unsupported image format")

            return True

    except (UnidentifiedImageError, OSError):
        raise ValueError("Invalid image file")


# 2. Generate SHA-256 fingerprint
def get_sha256(image_path):

    sha256 = hashlib.sha256()

    with open(image_path, "rb") as file:

        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


# 3. Generate perceptual hash
def get_phash(image_path):

    with Image.open(image_path) as img:

        img = img.convert("RGB")

        phash = imagehash.phash(img)

    return str(phash)


# 4. Process uploaded image
def process_image(image_path):

    validate_image(image_path)

    sha256_hash = get_sha256(image_path)

    perceptual_hash = get_phash(image_path)

    return {
        "sha256": sha256_hash,
        "phash": perceptual_hash
    }


# 5. Test image processing
if __name__ == "__main__":

    test_image = input("Enter image path: ").strip()

    try:

        result = process_image(test_image)

        print("\nImage processed successfully!")

        print("SHA-256:", result["sha256"])

        print("pHash:", result["phash"])

    except Exception as error:

        print("Error:", error)
