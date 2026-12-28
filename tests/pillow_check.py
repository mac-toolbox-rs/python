"""Pillow: python3 pillow_check.py [FONT.ttf [FOLDER]]. Writes and reads each format and draws; prints what differs from what is expected.
FOLDER has pictures of Pillow's own tests (Tests/images), which other computers decoded or drew."""
import io, os, sys, time
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops, ImageStat, ImageMath, features
print({n: features.version(n) for n in ("pil", "jpg", "zlib", "libtiff", "freetype2", "webp") if features.check(n)})
W = H = 128
im = Image.new("RGB", (W, H)); im.putdata([(x * 2, y * 2, (x ^ y) * 2) for y in range(H) for x in range(W)])
bad = 0
def check(what, good, more=""):
    global bad
    bad += not good; print("ok  " if good else "BAD ", what, more)
def trip(fmt, image=im, limit=0, **kw):
    try:
        b = io.BytesIO(); image.save(b, fmt, **kw); n = len(b.getvalue()); b.seek(0); back = Image.open(b); back.load()
        d = max(ImageStat.Stat(ImageChops.difference(image, back.convert(image.mode))).mean)
        check(f"{fmt} {image.mode} {kw}", d <= limit and back.size == image.size, f"{n} bytes, mean difference {d:.2f}")
    except Exception as e: check(f"{fmt} {image.mode} {kw}", False, repr(e))
for f in "PNG", "BMP", "PPM", "TGA", "SGI", "PCX": trip(f)
trip("PNG", im.convert("RGBA")); trip("PNG", im.convert("L")); trip("PNG", im.convert("1"))
trip("GIF", im.convert("L")); trip("ICO", im.convert("RGBA"), sizes=[(128, 128)])
trip("JPEG", limit=6, quality=90); trip("JPEG", limit=6, quality=90, progressive=True); trip("JPEG", im.convert("L"), 3); trip("JPEG", im.convert("CMYK"), 6)
trip("WEBP", lossless=True); trip("WEBP", im.filter(ImageFilter.GaussianBlur(6)), 4, quality=85); trip("WEBP", im.convert("RGBA"), lossless=True)
for c in "raw", "tiff_lzw", "tiff_adobe_deflate", "packbits", "lzma", "zstd": trip("TIFF", compression=c)
trip("TIFF", limit=6, compression="jpeg", quality=90); trip("TIFF", im.convert("1"), compression="group4")
check("pixel", im.getpixel((3, 5)) == (6, 10, 12) and im.convert("RGBA").tobytes()[:8] == bytes([0, 0, 0, 255, 2, 0, 2, 255]))
check("resize", im.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0)) == (127, 127, 127), im.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0)))
check("blur", max(ImageStat.Stat(ImageChops.difference(im.filter(ImageFilter.GaussianBlur(1)), im)).mean) < 12)
check("rotate", im.rotate(90).rotate(270).tobytes() == im.tobytes())
check("quantize", len(im.quantize(16).getcolors()) == 16)
check("math", ImageMath.lambda_eval(lambda a: a["convert"](a["x"] + 1, "L"), x=im.convert("L")).getpixel((0, 0)) == 1)
font = ImageFont.load_default(20); box = font.getbbox("Mac OS 9"); check("built-in font", 60 < box[2] < 120, box)
if len(sys.argv) > 1: f = ImageFont.truetype(sys.argv[1], 30); check("font", f.getlength("Mac") > 30, f.getname())
if len(sys.argv) > 2:
    sys.argv[1] = os.path.abspath(sys.argv[1]); os.chdir(sys.argv[2])
    def same(a, b, limit=0, mode="RGB"):
        x, y = Image.open(a) if isinstance(a, str) else a, Image.open(b)
        d = max(ImageStat.Stat(ImageChops.difference(x.convert(mode), y.convert(mode))).mean) if x.size == y.size else 999
        check(f"{a if isinstance(a, str) else 'drawn'} as {b}", d <= limit, f"mean difference {d:.2f}")
    same("hopper.webp", "hopper_webp_bits.ppm", .2);
    b = io.BytesIO(); Image.open("hopper.ppm").save(b, "WEBP"); same(Image.open(b), "hopper_webp_write.ppm", 1.1)
    same("hopper.jpg", "hopper.ppm", 4); same("hopper.gif", "hopper.ppm", 12); same("hopper.png", "hopper.ppm", 2.2)  # which are not quite the same picture
    t = Image.new("RGB", (300, 100), "white"); ImageDraw.Draw(t).text((10, 10), "Hello World!", "black", ImageFont.truetype(sys.argv[1], 40)); check("text drawn", 0 < t.convert("L").histogram()[0] < 9000, t.convert("L").histogram()[0])
    x = Image.new("RGB", (100, 100)); ImageDraw.Draw(x).ellipse((25, 25, 75, 75), fill="green", outline="blue"); same(x, "imagedraw_ellipse_RGB.png", 1)
    f = ImageFont.truetype(sys.argv[1], 20); x = Image.new("RGB", (300, 100)); ImageDraw.Draw(x).text((0, 0), "hey you\nyou are awesome\nthis looks awkward", font=f); same(x, "multiline_text.png", 1)
    os.chdir("..")
big = im.resize((1024, 768))
for name, f in [("resize 1024x768 to 512x384", lambda: big.resize((512, 384), Image.Resampling.LANCZOS)), ("Gaussian blur of 1024x768", lambda: big.filter(ImageFilter.GaussianBlur(3))),
                ("JPEG save 1024x768", lambda: big.save(io.BytesIO(), "JPEG")), ("convert to grey", lambda: big.convert("L"))]:
    t = time.time(); f(); print(f"      {name}: {time.time() - t:.2f} s")
print("all right" if not bad else f"{bad} BAD")
