# Draws a picture with the package Pillow, and saves it beside this program.
from PIL import Image, ImageDraw, ImageFont

picture = Image.new("RGB", (320, 200), "white")
draw = ImageDraw.Draw(picture)
for n, color in enumerate(("#61BB46", "#FDB827", "#F5821F", "#E03A3E", "#963D97", "#009DDC")):
    draw.rectangle((0, 20 + n * 27, 320, 46 + n * 27), fill=color)
draw.text((60, 80), "Hello, Mac!", "white", ImageFont.load_default(40))
picture.save("picture.jpg", quality=90)
print("picture.jpg is made:", picture.size)
