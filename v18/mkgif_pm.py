from PIL import Image, ImageDraw, ImageFont
import os
T = "C:/Users/USER/AppData/Local/Temp/solidcraft-mcp-22600-b0166b0/"
out = "C:/Users/USER/Documents/SolidCraft Projects/3D Print Fleet/v18/"
font = ImageFont.truetype("arial.ttf", 14); fb = ImageFont.truetype("arialbd.ttf", 14); fs_ = ImageFont.truetype("arialbd.ttf", 12)
GRY, TEA, ORG = (40, 40, 40), (23, 130, 150), (230, 120, 30)
def build(src, crop, scale, title, sub, name, dur=90, cols=48):
    H, F = 50, 22; fr = []
    for k in range(1, 71):
        for s in range(1, 5):
            im = Image.open(f"{T}{src}/L{k:02d}/frame-{s:04d}.png").convert("RGB").crop(crop)
            if scale != 1: im = im.resize((int(im.width*scale), int(im.height*scale)), Image.LANCZOS)
            c = Image.new("RGB", (im.width, im.height+H+F), "white"); c.paste(im, (0, H))
            d = ImageDraw.Draw(c)
            d.text((6, 3), title, fill=GRY, font=font); d.text((6, 24), sub, fill=TEA, font=fb)
            y = H+im.height+6; w = im.width-150
            d.rectangle((6, y, 6+w, y+8), outline=GRY); d.rectangle((6, y, 6+w*k/70, y+8), fill=ORG)
            d.text((w+14, y-3), f"layer {k:2d}/70  ({k}\")", fill=GRY, font=fs_)
            fr.append(c)
    p0 = fr[-1].quantize(colors=cols, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [x.quantize(palette=p0, dither=Image.Dither.NONE) for x in fr]
    durs = [dur]*len(q); durs[-1] = 2500
    q[0].save(out+name, save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=True)
    print(name, os.path.getsize(out+name)//1024, "KB", len(fr))
D = chr(34)
build("pmA", (180, 120, 600, 530), 1.2, "v18c Print Me: a 5'10" + D + " person, 1" + D + " layers, 70 layers (time-lapse)",
      "1 drone pass = 1 layer; shelf drops 1" + D + " per layer", "V18c Print Me.gif")
build("pmS", (150, 95, 650, 545), 1.0, "v18c Print Me, side view from the right",
      "same machine and drone flow as v18c; only the print changed", "V18c Print Me Side.gif")
