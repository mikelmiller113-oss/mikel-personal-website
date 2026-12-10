from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json

base = Path(__file__).parent
result = []
for n in (0, 1):
    image = Image.open(base / f'light-{n}.jpg').convert('RGB').resize((450, 300), Image.Resampling.LANCZOS)
    mask = Image.new('1', image.size)
    pixel = image.load(); out = mask.load()
    for y in range(8, 299):
        for x in range(20, 448):
            r,g,b = pixel[x,y]
            # Isolate the light cyan screen printing from the dark blue board.
            out[x,y] = g > 100 and b > 140 and g > r * 1.18 and b > r * 1.25 and g > b * .58
            # Exclude the hardware and edge reflections; the ring is modeled separately.
            if (n == 0 and (x > 435 or (x < 32 and y < 32) or (x < 60 and y > 200))) or (n == 1 and (y > 260 or (x > 418 and y < 32))):
                out[x,y] = False
    if n == 0:
        draw = ImageDraw.Draw(mask)
        # The photo cuts into the lower lettering; recreate the visible wording
        # as the same geometric silk printing used for the rest of the artwork.
        draw.rectangle((275, 256, 449, 299), fill=0)
        font_path = 'C:/Windows/Fonts/arialbd.ttf'
        draw.text((282, 256), 'LYK NB666', font=ImageFont.truetype(font_path, 17), fill=1)
        draw.text((282, 277), '@GORGEOUS CJM', font=ImageFont.truetype(font_path, 15), fill=1)
    # Runs form individual raised geometry instead of a photograph on the card.
    runs=[]
    for y in range(mask.height):
        x=0
        while x < mask.width:
            if not out[x,y]: x+=1; continue
            start=x
            while x < mask.width and out[x,y]: x+=1
            if x-start >= 2: runs.append([start,y,x-start])
    result.append(runs)
    mask.convert('L').save(base / f'light-mask-{n}.png')
(base / 'light-art.js').write_text('window.LIGHT_ART = '+json.dumps(result,separators=(',',':'))+';',encoding='utf-8')
