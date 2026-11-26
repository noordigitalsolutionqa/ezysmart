from PIL import Image, ImageDraw
from pathlib import Path

output = Path('static/pwa/icons')
output.mkdir(parents=True, exist_ok=True)

sizes = [
    72, 96, 128, 144,
    152, 180, 192, 384, 512
]

def generate_icon(size, filename):

    image = Image.new(
        'RGB',
        (size, size),
        '#211E1C'
    )

    draw = ImageDraw.Draw(image)

    gold = '#C99B83'
    ivory = '#FAF7F3'

    def p(value):
        return int(value * size)

    draw.rounded_rectangle(
        [p(.25), p(.36), p(.75), p(.77)],
        radius=p(.05),
        outline=gold,
        width=max(2, p(.025))
    )

    draw.arc(
        [p(.38), p(.20), p(.62), p(.51)],
        start=180,
        end=360,
        fill=gold,
        width=max(2, p(.025))
    )

    draw.line(
        [
            (p(.58), p(.46)),
            (p(.43), p(.46)),
            (p(.43), p(.66)),
            (p(.58), p(.66))
        ],
        fill=ivory,
        width=max(2, p(.035))
    )

    draw.line(
        [
            (p(.43), p(.56)),
            (p(.55), p(.56))
        ],
        fill=ivory,
        width=max(2, p(.035))
    )

    image.save(output / filename)

for size in sizes:

    generate_icon(
        size,
        f'icon-{size}.png'
    )

generate_icon(512, 'maskable-512.png')

print('Application icons generated successfully.')
