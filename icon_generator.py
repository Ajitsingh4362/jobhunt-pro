"""
JobHunt Pro - Icon Generator
Creates a professional briefcase icon programmatically using Pillow.
"""

import os
from PIL import Image, ImageDraw, ImageFont
import sys

def create_icon():
    """Create a professional briefcase/target icon for the app."""
    sizes = [16, 32, 48, 64, 128, 256]
    images = []

    for size in sizes:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Background circle
        margin = size * 0.05
        draw.ellipse([margin, margin, size - margin, size - margin],
                     fill=(30, 58, 95, 255))  # Dark navy

        # Briefcase body
        bw = size * 0.55
        bh = size * 0.38
        bx = (size - bw) / 2
        by = size * 0.42
        radius = max(1, size * 0.06)

        # Draw briefcase body
        draw.rounded_rectangle([bx, by, bx + bw, by + bh],
                                radius=radius, fill=(255, 255, 255, 230))

        # Briefcase handle
        hw = bw * 0.35
        hh = size * 0.12
        hx = (size - hw) / 2
        hy = by - hh
        ht = max(1, int(size * 0.04))
        draw.rounded_rectangle([hx, hy, hx + hw, by + ht],
                                radius=max(1, size * 0.04),
                                outline=(255, 255, 255, 230), width=ht, fill=None)

        # Middle divider line on briefcase
        mid_y = by + bh / 2
        draw.line([(bx + radius, mid_y), (bx + bw - radius, mid_y)],
                  fill=(30, 58, 95, 200), width=max(1, int(size * 0.03)))

        # Latch in center
        lw = size * 0.08
        lh = size * 0.08
        lx = (size - lw) / 2
        ly = mid_y - lh / 2
        draw.rectangle([lx, ly, lx + lw, ly + lh], fill=(255, 200, 50, 255))

        images.append(img)

    # Save as .ico
    out_dir = os.path.dirname(os.path.abspath(__file__))
    ico_path = os.path.join(out_dir, "assets", "jobhunt.ico")
    png_path = os.path.join(out_dir, "assets", "jobhunt.png")
    os.makedirs(os.path.join(out_dir, "assets"), exist_ok=True)

    images[0].save(ico_path, format="ICO", sizes=[(s, s) for s in sizes],
                   append_images=images[1:])
    images[-1].save(png_path, format="PNG")
    print(f"Icon saved: {ico_path}")
    return ico_path

if __name__ == "__main__":
    create_icon()
