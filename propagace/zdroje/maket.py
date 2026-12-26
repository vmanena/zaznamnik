from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
S=3
B='#18191c';Y='#ffda38';BG='#f6f6f2';P='#fff2b7';WHITE='#ffffff'
FONT=Path(__file__).resolve().parent/'fonty'
def build():
    im=Image.new('RGB',(974*S,936*S),BG);d=ImageDraw.Draw(im)
    def pos(t):return tuple(round(x*S) for x in t)
    def rr(box,r,fill,outline=None,w=1):d.rounded_rectangle(pos(box),r*S,fill,outline,w*S)
    def line(points,fill=B,w=1):d.line([pos(p) for p in points],fill=fill,width=w*S)
    def txt(x,y,s,size=16,bold=False,fill=B,anchor='lt'):
        f=ImageFont.truetype(str(FONT/('Inter_700Bold.ttf' if bold else 'Inter_400Regular.ttf')),size*S)
        d.text(pos((x,y)),s,font=f,fill=fill,anchor=anchor)
    def dot(box,fill):d.ellipse(pos(box),fill=fill)
    dot((221,35,252,66),Y);dot((230,44,243,57),B)
    txt(263,35,'Záznamník',32,True)
    txt(751,47,'Jak to funguje?',13,True,anchor='rt')
    txt(221,86,'Nahrávejte zvuk i video z webových stránek.',16,False)
    rr((225,120,757,740),16,B)
    rr((220,114,752,734),16,WHITE,B,2)
    txt(240,139,'Název souboru',14,True);txt(479,139,'Co nahrávat',14,True)
    rr((240,162,454,202),8,BG,B,1);txt(253,175,'Přednáška',16,True)
    rr((467,162,599,202),8,P,B,2);txt(533,182,'Pouze zvuk',14,True,anchor='mm')
    rr((607,162,731,202),8,WHITE,B,1);txt(669,182,'Obraz a zvuk',13,True,anchor='mm')
    rr((240,223,256,239),3,WHITE,B,1);txt(265,225,'Úsporný zvuk pro řeč',14,True)
    d.polygon([pos((240,258)),pos((240,270)),pos((249,264))],fill=B);txt(257,256,'Časovač a pokročilé nastavení',15,True)
    rr((240,286,731,438),12,B)
    txt(257,303,'Připraveno',15,True,Y);txt(257,332,'00:00:00',47,True,WHITE)
    rr((257,396,714,406),5,'#4d4e50');txt(257,415,'Úroveň zvuku',11,True,WHITE)
    rr((240,451,731,496),8,Y,B,2)
    txt(485,473,'●  Vybrat kartu a nahrávat',18,True,anchor='mm')
    rr((240,518,256,534),3,WHITE,B,1);txt(266,519,'Automatické snímky při změně obrazu',15,True)
    for i,lab in enumerate(['Připravte si přednášku.','Vyberte kartu a nahrávejte.','Povolte sdílení zvuku karty.','Spusťte přehrávání.']):
        y=564+i*30;dot((240,y,261,y+21),Y);txt(250.5,y+10.5,str(i+1),12,True,anchor='mm');txt(271,y+2,lab,15)
    d.polygon([pos((240,702)),pos((240,714)),pos((249,708))],fill=B);txt(257,700,'Tipy k delšímu nahrávání',15,True)
    txt(486,762,'Vaše nahrávky zůstávají u vás.',19,True,anchor='mt')
    txt(486,789,'Vše probíhá přímo v prohlížeči.',14,anchor='mt')
    line([(220,808),(752,808)],'#d6d6d0',1)
    txt(480,833,'Hodí se vám Záznamník?',14,True,anchor='rm')
    # slightly enlarged actual label and cup symbol for recognizability
    rr((503,819,619,850),15,P,B,1)
    # coffee pictogram
    rr((512,828,523,839),3,WHITE,B,1)
    d.arc(pos((521,829,528,837)),-90,90,fill=B,width=S)
    line([(510,842),(529,842)],B,1)
    txt(533,835,'Kupte mi kafe',12,True,anchor='lm')
    txt(486,880,'Václav Maněna  ·  Zdrojový kód  ·  Jak to funguje?',13,False,'#666666',anchor='mm')
    return im

if __name__=='__main__':build().save(Path(__file__).resolve().parent/'stylized-page.png')
