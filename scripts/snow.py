"""Add lightweight, looping snow to the profile's self-contained images."""
from base64 import b64encode
from pathlib import Path
from random import Random

from PIL import Image

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def snowy(source):
    with Image.open(source) as image:
        width, height = image.size
    name = source.stem
    rng = Random(name)
    scene = name in ("workspace", "skyline")
    data = b64encode(source.read_bytes()).decode()
    # Two copies of each tile meet exactly at the loop boundary.
    svg = [f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
 width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<style>
@keyframes fall {{ to {{ transform: translateY(320px) }} }}
@keyframes drift {{ from {{ transform: translateX(-9px) }} to {{ transform: translateX(9px) }} }}
.fall {{ animation: fall 14s linear infinite }}
.near {{ animation-duration: 9s }}
.drift {{ animation: drift 4s ease-in-out infinite alternate }}
@media (prefers-reduced-motion: reduce) {{ .snow {{ display:none }} }}
</style>
<image width="{width}" height="{height}" xlink:href="data:image/{source.suffix[1:]};base64,{data}"/>''']
    if name == "workspace":
        # Leave the nameplate and scrolling terminal clear.
        clear = "M310 40h324v65H310Z M350 115h278v165H350Z"
    elif name == "activity":
        clear = "M32 128h598v90H32Z"
    elif name == "about":
        clear = "M774 45h148v148H774Z"
    else:
        clear = ""
    svg.append(f'''<clipPath id="bounds"><path clip-rule="evenodd" d="M0 0H{width}V{height}H0Z {clear}"/></clipPath>
<g class="snow" clip-path="url(#bounds)" fill="#d7edff">''')
    for layer, size in enumerate((2, 3)):
        count = round(width / (19 if scene else 33) * (1 if layer == 0 else .65))
        alpha = ((.55,.83) if scene else (.30,.53))[layer]
        dots = []
        for i in range(count):
            x, y = rng.randrange(width), rng.randrange(320)
            dots.append(f"M{x} {y}h{size}v{size}h-{size}Z")
            if layer and i % 4 == 0:
                dots.append(f"M{x-1} {y+1}h5v1h-5Z M{x+1} {y-1}h1v5h-1Z")
        speed = "fall near" if layer else "fall"
        svg.append(f'<g class="{speed}" opacity="{alpha}"><g class="drift" style="animation-delay:-{layer*4}s">')
        svg.append(f'<path id="layer{layer}" d="{"".join(dots)}"/>')
        for offset in range(-320, height, 320):
            if offset:
                svg.append(f'<use xlink:href="#layer{layer}" y="{offset}"/>')
        svg.append("</g></g>")
    svg.append("</g></svg>")
    source.with_suffix(".svg").write_text("\n".join(svg))


if __name__ == "__main__":
    for source in sorted(ASSETS.iterdir()):
        if source.suffix == ".gif" or (source.suffix == ".png" and source.stem not in {"activity","workspace-preview"}):
            snowy(source)
