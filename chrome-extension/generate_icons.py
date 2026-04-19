"""Generate placeholder PNG icons for the Chrome extension."""

import os

try:
    from PIL import Image, ImageDraw, ImageFont

    def make_icon(size, path):
        img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        # Background circle
        draw.ellipse([0, 0, size - 1, size - 1], fill=(0, 212, 255, 230))
        # Inner circle
        m = size // 6
        draw.ellipse([m, m, size - m - 1, size - m - 1], fill=(7, 11, 20, 200))
        # Shield shape (simplified)
        cx, cy = size // 2, size // 2
        r = size // 4
        pts = [cx, cy - r, cx + r, cy - r // 2, cx + r, cy + r // 3, cx, cy + r, cx - r, cy + r // 3, cx - r, cy - r // 2]
        draw.polygon(pts, fill=(0, 212, 255, 255))
        img.save(path, 'PNG')
        print(f'Created {path}')

    os.makedirs('icons', exist_ok=True)
    for sz in [16, 48, 128]:
        make_icon(sz, f'icons/icon{sz}.png')
    print('✅ Icons generated successfully.')

except ImportError:
    print('Pillow not installed. Creating minimal 1x1 transparent PNGs as placeholders.')
    import struct, zlib

    def make_minimal_png(path):
        # Minimal valid 1×1 transparent PNG
        def chunk(name, data):
            c = struct.pack('>I', len(data)) + name + data
            return c + struct.pack('>I', zlib.crc32(name + data) & 0xFFFFFFFF)
        png = (b'\x89PNG\r\n\x1a\n'
               + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
               + chunk(b'IDAT', zlib.compress(b'\x00\xff\xff\xff'))
               + chunk(b'IEND', b''))
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        with open(path, 'wb') as f:
            f.write(png)
        print(f'Created placeholder {path}')

    for sz in [16, 48, 128]:
        make_minimal_png(f'icons/icon{sz}.png')
    print('✅ Placeholder icons created.')
