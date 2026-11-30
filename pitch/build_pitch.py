"""Package presentation-skill renders as PDF without changing slide content."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
root=Path(__file__).resolve().parents[1]
renders=root/'tmp/presentation-build'
for n in range(1,8):
    if not (renders/f'slide-{n}.png').exists():
        raise SystemExit('Run build_presentation.mjs first.')
canvas=Canvas(str(root/'pitch/ShadeShift-LaunchPad-Pitch.pdf'),pagesize=(960,540))
canvas.setTitle('ShadeShift - LaunchPad Pitch')
canvas.setAuthor('Aabid Anas and Jay Rana')
for n in range(1,8):
    canvas.drawImage(ImageReader(str(renders/f'slide-{n}.png')),0,0,width=960,height=540)
    canvas.showPage()
canvas.save()
print('Saved seven-slide PDF.')
