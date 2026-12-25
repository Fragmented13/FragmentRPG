# Lays a thin 5% grid with numbers (0..100 of width and height) over pictures, so that places can be read off.
import sys, os
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; ft = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11)
for f in sys.argv[2:]:
    im = Image.open(f).convert("RGB"); 
    if im.width != 1280: im = im.resize((1280, round(im.height*1280/im.width)), Image.LANCZOS)
    o = Image.new("RGBA", im.size, (0,0,0,0)); d = ImageDraw.Draw(o); W, H = im.size
    for i in range(0, 100, 5):
        x, y = W*i/100, H*i/100; a = 110 if i%10==0 else 50
        d.line([(x,0),(x,H)], fill=(0,255,255,a)); d.line([(0,y),(W,y)], fill=(0,255,255,a))
        if i%10==0:
            for yy in (1, H//2): d.text((x+2,yy), str(i), fill=(255,255,0,255), font=ft, stroke_width=1, stroke_fill=(0,0,0,255))
            for xx in (1, W//2): d.text((xx,y+2), str(i), fill=(255,140,255,255), font=ft, stroke_width=1, stroke_fill=(0,0,0,255))
    im = Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")
    p = f.split("/"); n = p[-2]+"_"+p[-1].split(".")[0]+".jpg"; im.save(os.path.join(out,n), quality=85); print(n)
