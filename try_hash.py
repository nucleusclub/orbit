from src.fingerprint import get_phash

a = get_phash("photos/img1.jpg")
b = get_phash("photos/img2.jpg")
print("same image:", a - a)
print("different images:", a - b)