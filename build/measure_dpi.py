import fitz, os

BASE = r"C:\Users\nicomakilove\.minimax\sessions\mvs_e94a67354e2946859dd6b0b95d17883a\workspace\vrih_templates"
PDF  = os.path.join(BASE, "vrih_submission", "VRIH-technical-paper.pdf")
FIG  = os.path.join(BASE, "vrih_submission", "figures")

doc = fitz.open(PDF)
print("page size (pt):", doc[0].rect.width, "x", doc[0].rect.height)
TEXTW = None
for pno in range(doc.page_count):
    for info in doc[pno].get_image_info():
        w = info["bbox"][2] - info["bbox"][0]
        print(f"  page {pno+1}: image placed width = {w:.1f} pt = {w/72:.3f} in")
        if TEXTW is None:
            TEXTW = w

if TEXTW:
    print(f"\n=> placed width = {TEXTW:.1f} pt ({TEXTW/72:.3f} in)")
    from PIL import Image
    for f, kind in [("fig1.jpg", "photograph/composite"), ("fig2.png", "diagram/line-art")]:
        im = Image.open(os.path.join(FIG, f))
        w, h = im.size
        dpi = w / (TEXTW / 72)
        need300 = TEXTW / 72 * 300
        need1000 = TEXTW / 72 * 1000
        print(f"\n{f}  {kind}: {w}x{h}")
        print(f"   effective dpi at placed width = {dpi:.0f}")
        print(f"   need for  300 dpi (photo)  = {need300:.0f} px  -> {'OK' if w>=need300 else 'SHORT'}")
        print(f"   need for 1000 dpi (lineart)= {need1000:.0f} px  -> {'OK' if w>=need1000 else 'SHORT'}")
        # target width to hit 1000 dpi
        print(f"   to reach 1000 dpi -> upscale to {need1000:.0f} px wide (scale {need1000/w:.2f}x)")
doc.close()
