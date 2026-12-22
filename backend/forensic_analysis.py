
import cv2
import pytesseract
import numpy as np

from PIL import Image
from PIL.ExifTags import TAGS
from pathlib import Path


def extract_metadata(image_path):

    image = Image.open(image_path)

    metadata = {
        "format": image.format,
        "width": image.width,
        "height": image.height,
        "mode": image.mode,
        "exif": {}
    }

    for tag_id, value in image.getexif().items():

        tag = TAGS.get(tag_id, str(tag_id))

        if isinstance(value, bytes):
            value = value.decode("utf-8", errors="replace")

        metadata["exif"][tag] = str(value)

    return metadata


def extract_text(image_path):

    image = cv2.imread(str(image_path))

    if image is None:
        return {
            "text": "",
            "message": "Could not read image"
        }

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    text = pytesseract.image_to_string(
        gray,
        config="--psm 6"
    )

    return {
        "text": text.strip(),
        "message": "OCR completed"
    }


def generate_ela(image_path):

    original = Image.open(image_path).convert("RGB")

    temporary_path = Path("uploads/ela_temp.jpg")
    output_path = Path("uploads/ela_result.jpg")

    temporary_path.parent.mkdir(exist_ok=True)

    original.save(
        temporary_path,
        "JPEG",
        quality=90
    )

    recompressed = Image.open(temporary_path).convert("RGB")

    original_array = np.asarray(original).astype("int16")
    recompressed_array = np.asarray(recompressed).astype("int16")

    difference = np.abs(original_array - recompressed_array)

    amplified = np.clip(difference * 10, 0, 255).astype("uint8")

    Image.fromarray(amplified).save(output_path)

    temporary_path.unlink(missing_ok=True)

    return str(output_path)


def highlight_suspicious_regions(ela_path):

    image = cv2.imread(str(ela_path))

    if image is None:
        return {
            "highlighted_image": None,
            "regions": [],
            "message": "ELA image unavailable"
        }

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # Threshold based on the ELA difference intensity
    threshold = max(
        25,
        int(np.percentile(gray, 95))
    )

    _, mask = cv2.threshold(
        gray,
        threshold,
        255,
        cv2.THRESH_BINARY
    )

    kernel = np.ones((5, 5), np.uint8)

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        kernel
    )

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    highlighted = cv2.imread(str(ela_path))

    regions = []

    for contour in contours:

        x, y, w, h = cv2.boundingRect(contour)

        if w * h < 100:
            continue

        cv2.rectangle(
            highlighted,
            (x, y),
            (x + w, y + h),
            (0, 0, 255),
            2
        )

        regions.append({
            "x": x,
            "y": y,
            "width": w,
            "height": h
        })

    output_path = "uploads/suspicious_regions.jpg"

    cv2.imwrite(
        output_path,
        highlighted
    )

    return {
        "highlighted_image": output_path,
        "regions": regions,
        "message": "Potential ELA anomalies highlighted; not proof of manipulation"
    }


def analyze_image(image_path):

    metadata = extract_metadata(image_path)

    ocr = extract_text(image_path)

    ela_path = generate_ela(image_path)

    suspicious = highlight_suspicious_regions(
        ela_path
    )

    return {
        "metadata": metadata,
        "ocr": ocr,
        "ela_image": ela_path,
        "suspicious_regions": suspicious
    }
