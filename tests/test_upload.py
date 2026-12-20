import sys, io
sys.path.insert(0, ".")
from src.fingerprint import get_phash

with open("photos/img1.jpg", "rb") as f:
    uploaded = io.BytesIO(f.read())   # acts like an uploaded file

d = get_phash(uploaded) - get_phash("photos/img1.jpg")
print("upload vs path distance:", d)