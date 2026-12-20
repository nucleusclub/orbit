import io
from PIL import Image

def crop_40(img):
    # keeps the center 60% of width and height
    w, h = img.size
    dx, dy = int(w * 0.2), int(h * 0.2)
    return img.crop((dx, dy, w - dx, h - dy))

def jpeg_60(img):
    # re-saves as a low quality JPEG
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=60)
    buf.seek(0)
    return Image.open(buf)

def resize_50(img):
    # makes the image half the width and height
    return img.resize((img.width // 2, img.height // 2))

def screenshot(img):
    # shrink, then compress: like a screenshot sent over chat
    return jpeg_60(resize_50(img))