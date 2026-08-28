import fitz
import os

svg_template = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="{size}" height="{size}">
  <defs>
    <linearGradient id="saffron" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f97316"/>
      <stop offset="100%" stop-color="#ea580c"/>
    </linearGradient>
  </defs>
  <rect width="512" height="512" rx="110" fill="url(#saffron)"/>
  <circle cx="256" cy="256" r="210" fill="#ffffff" opacity="0.95"/>
  <path d="M256 120 L256 380 M150 170 L362 170 M150 170 L110 270 L190 270 Z M362 170 L322 270 L402 270 Z M200 380 L312 380" stroke="#ea580c" stroke-width="24" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  <circle cx="150" cy="270" r="40" fill="#ea580c" opacity="0.2"/>
  <circle cx="362" cy="270" r="40" fill="#ea580c" opacity="0.2"/>
</svg>"""

static_dir = os.path.join(os.path.dirname(__file__), "..", "app", "static")

for size in [192, 512]:
    svg_code = svg_template.format(size=size)
    svg_doc = fitz.open(stream=svg_code.encode("utf-8"), filetype="svg")
    page = svg_doc[0]
    zoom = size / 512.0
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    out_file = os.path.join(static_dir, f"icon-{size}.png")
    pix.save(out_file)
    print(f"Generated PWA icon: {out_file} ({size}x{size})")
