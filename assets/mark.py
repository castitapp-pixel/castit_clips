from PIL import Image, ImageDraw
SS=4320; OUT=1080; u=SS/40
NAVY=(0x16,0x25,0x3B); GOLD=(0xE0,0xB7,0x66); BLUE=(0x8F,0xB6,0xEC)
def build(rounded=False,pad=1.0):
    im=Image.new("RGBA",(SS,SS),(0,0,0,0)); d=ImageDraw.Draw(im)
    if rounded: d.rounded_rectangle([0,0,SS-1,SS-1],radius=10*u,fill=NAVY+(255,))
    else: d.rectangle([0,0,SS,SS],fill=NAVY+(255,))
    layer=Image.new("RGBA",(SS,SS),(0,0,0,0)); ld=ImageDraw.Draw(layer)
    def P(x,y): return (SS/2+(x-20)*u*pad, SS/2+(y-20)*u*pad)
    pts=[(18.5,7),(21.5,7),(21.5,12),(26,12),(26,15),(21.5,15),(21.5,23),(18.5,23),(18.5,15),(14,15),(14,12),(18.5,12)]
    poly=[P(*p) for p in pts]
    ld.polygon(poly,fill=GOLD+(255,)); ld.line(poly+[poly[0],poly[1]],fill=GOLD+(255,),width=int(0.8*u*pad),joint="curve")
    for rx,ry,sw,op in ((5,2,2,1),(9.5,3.8,1.7,.7),(14,5.4,1.4,.4)):
        ov=Image.new("RGBA",(SS,SS),(0,0,0,0)); od=ImageDraw.Draw(ov)
        cx,cy=P(20,29); w=int(sw*u*pad); h=w/2
        od.ellipse([cx-rx*u*pad-h,cy-ry*u*pad-h,cx+rx*u*pad+h,cy+ry*u*pad+h],outline=BLUE+(int(255*op),),width=w)
        # carve inner so stroke is centered on the path
        layer.alpha_composite(ov)
    im.alpha_composite(layer)
    return im.resize((OUT,OUT),Image.LANCZOS)
build().convert("RGB").save("cast_it_instagram_profile.png",quality=95)
build(rounded=True).save("cast_it_mark_rounded.png")
# circle crop preview
p=Image.open("cast_it_instagram_profile.png").convert("RGBA").resize((420,420))
mk=Image.new("L",(420,420),0); ImageDraw.Draw(mk).ellipse([0,0,419,419],fill=255); p.putalpha(mk)
sh=Image.new("RGBA",(900,460),(245,245,245,255)); sh.alpha_composite(p,(20,20))
r=Image.open("cast_it_mark_rounded.png").resize((420,420)); sh.alpha_composite(r,(460,20)); sh.convert("RGB").save("preview.png")
