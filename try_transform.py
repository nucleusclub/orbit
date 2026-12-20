from PIL import Image
from src.transform import crop_40, jpeg_60, resize_50, screenshot

img = Image.open("photos/img1.jpg")
crop_40(img).save("results/crop.jpg")
jpeg_60(img).save("results/jpeg.jpg")
resize_50(img).save("results/resize.jpg")
screenshot(img).save("results/shot.jpg")
print("done")