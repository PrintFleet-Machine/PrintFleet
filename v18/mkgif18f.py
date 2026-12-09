from PIL import Image, ImageDraw, ImageFont
import glob, os
T = "C:/Users/USER/AppData/Local/Temp/solidcraft-mcp-3852-d5e4018/"
out = "C:/Users/USER/Documents/SolidCraft Projects/3D Print Fleet/v18/"
font = ImageFont.truetype("arial.ttf", 14); fb = ImageFont.truetype("arialbd.ttf", 14); fs_ = ImageFont.truetype("arialbd.ttf", 12)
GRY, GRN, TEA, RED = (40, 40, 40), (33, 140, 80), (23, 130, 150), (192, 57, 43)
TT = 234
def build(src, crop, scale, title, sub, name, dur=90, cols=40):
    fs = sorted(glob.glob(T + src + "/frame-*.png"))[:-1][::2]
    H, F = 50, 22; fr = []
    for f in fs:
        t = int(os.path.basename(f)[6:10]) - 1
        im = Image.open(f).convert("RGB").crop(crop)
        if scale != 1: im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        c = Image.new("RGB", (im.width, im.height + H + F), "white"); c.paste(im, (0, H))
        d = ImageDraw.Draw(c)
        d.text((6, 3), title, fill=GRY, font=font)
        d.text((6, 24), sub, fill=TEA, font=fb)
        y = H + im.height + 6; w = im.width - 70
        d.rectangle((6, y, 6 + w, y + 8), outline=GRY)
        x = 6 + w * t / TT; d.rectangle((x - 2, y - 3, x + 2, y + 11), fill=RED)
        d.text((w + 14, y - 3), f"f {t:3d}", fill=GRY, font=fs_)
        fr.append(c)
    p0 = fr[15].quantize(colors=cols, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [x.quantize(palette=p0, dither=Image.Dither.NONE) for x in fr]
    q[0].save(out + name, save_all=True, append_images=q[1:], duration=dur * 2, loop=0, optimize=True)
    print(name, os.path.getsize(out + name) // 1024, "KB", len(fr))
Q, D = chr(39), chr(34)
build("v18f_frames", (180, 120, 600, 530), 1.2, "v18f: 8 x 5 kg spools at the back, right over the door",
      "lowest spool 3.3 in over the door; width 6 ft 3.5 in", "V18f Full Machine.gif")
build("v18f_side", (150, 95, 650, 545), 1.0, "v18f side view from the right: spools over the drone door",
      "core flow as v18; bay entry, shelf transfer not animated", "V18f Side View.gif")
