from PIL import Image,ImageDraw,ImageFilter,ImageFont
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
