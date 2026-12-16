from PIL import ImageOps,Image,ImageDraw,ImageFilter,ImageFont
def mark(n):
    im=Image.open("logo.png").convert("RGBA").crop((77,99,915,937))
    m=Image.new("L",im.size); ImageDraw.Draw(m).ellipse([1,1,im.width-2,im.height-2],fill=255)
    im.putalpha(m); return im.resize((n,n),Image.LANCZOS)
def card(w,h,file):
    im=Image.new("RGB",(w,h),(9,12,24)); d=ImageDraw.Draw(im)
    for x in range(0,w,32): d.line([(x,0),(x,h)],fill=(18,24,48))
    for y in range(0,h,32): d.line([(0,y),(w,y)],fill=(18,24,48))
    s=int(min(w,h)*.38); logo=mark(s); im.paste(logo,((w-s)//2,int(h*.12)),logo)
    for i,(t,size,c) in enumerate((("COREVISION",.11,"white"),("DEEP ANALYZER",.07,"#2fd8ff"),("A NeatStudio Product",.05,"#b46bff"),("Created by Lakshan Chaturanga",.045,"#9aa3c8"))):
        d.text((w/2,h*.12+s+min(w,h)*(.1+i*.11)),t,font=ImageFont.load_default(size=int(min(w,h)*size)),fill=c,anchor="mm")
    im.save(file)
mark(256).save("icon.ico",sizes=[(n,n) for n in (16,32,48,64,128,256)])
card(600,380,"splash.png"); card(656,1256,"wizard.bmp"); bg=Image.new("RGB",(138,138),(32,32,32)); m=mark(138); bg.paste(m,(0,0),m); bg.save("small.bmp")

# neon installer side panel
import random,math,wave,struct
from PIL import ImageChops
W,H=656,1256; random.seed(7)
bg=ImageOps.colorize(Image.linear_gradient("L").resize((W,H)),(6,8,20),(40,12,72))
neon=Image.new("RGB",(W,H)); d=ImageDraw.Draw(neon); cols=[(47,216,255),(155,77,255),(255,59,141)]
for i in range(34):
    x,y=random.randrange(W),random.choice([random.randrange(0,200),random.randrange(800,H)]); c=random.choice(cols)
    x2=x+random.choice([-1,1])*random.randrange(30,90)
    d.line([(x,y),(x,y+60),(x2,y+100),(x2,y+160)],fill=c,width=2); d.ellipse([x2-5,y+155,x2+5,y+165],outline=c,width=2)
for r,c,a in ((245,cols[0],20),(275,cols[1],200),(305,cols[2],320)):
    d.arc([W/2-r,430-r,W/2+r,430+r],a,a+250,fill=c,width=4)
bg=ImageChops.screen(ImageChops.screen(bg,neon.filter(ImageFilter.GaussianBlur(10))),neon)
logo=mark(440); bg.paste(logo,(108,210),logo); d=ImageDraw.Draw(bg)
for t,y,size,c in (("COREVISION",800,76,"white"),("DEEP ANALYZER",872,40,"#2fd8ff"),("A NeatStudio Product",1150,30,"#c59bff"),("Created by Lakshan Chaturanga",1196,26,"#aab3d8")):
    d.text((W/2,y),t,font=ImageFont.load_default(size=size),fill=c,anchor="mm")
bg.save("wizard.bmp")
def chime(file,notes):
    rate=44100; buf=[0.0]*int(rate*(len(notes)*.11+.5))
    for k,f in enumerate(notes):
        start=int(k*.11*rate)
        for i in range(int(rate*.5)):
            t=i/rate; buf[start+i]+=.16*math.sin(2*math.pi*f*t)*min(1,t/.01)*math.exp(-7*t)
    with wave.open(file,"wb") as w:
        w.setparams((1,2,rate,0,"NONE","")); w.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,v))*32767)) for v in buf))
chime("intro.wav",[523,784,1047]); chime("done.wav",[784,988,1175,1568])
