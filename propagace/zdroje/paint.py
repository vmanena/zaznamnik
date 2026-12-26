from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, subprocess, sys
W,H=1280,720
B='#18191c'; Y='#ffda38'; BG='#f6f6f2'; P='#fff2b7'; WHITE='#ffffff'
FONT=Path(__file__).resolve().parent/'fonty'
fonts={}
PAGE=Image.open(Path(__file__).parent/'stylized-page.png').convert('RGB')
def ease(x):
    x=max(0,min(1,x)); return x*x*(3-2*x)
def f(size,bold=False):
    k=(size,bold)
    if k not in fonts: fonts[k]=ImageFont.truetype(str(FONT/('Inter_700Bold.ttf' if bold else 'Inter_400Regular.ttf')),size)
    return fonts[k]
def frame(t):
    im=Image.new('RGB',(W,H),WHITE); d=ImageDraw.Draw(im)
    def txt(x,y,s,size=24,bold=False,fill=B,anchor='lt'):
        d.text((x,y),s,font=f(size,bold),fill=fill,anchor=anchor)
    def rr(box,r,fill,outline=None,width=1):d.rounded_rectangle(box,r,fill,outline,width)
    def wrap(s,size,maxw,bold=False):
        rows=[]; row=''
        for word in s.split():
            test=(row+' '+word).strip()
            if d.textlength(test,font=f(size,bold))>maxw and row:rows.append(row);row=word
            else:row=test
        rows.append(row);return rows
    def brand(x,y,invert=False):
        d.ellipse((x,y,x+35,y+35),fill=B if invert else Y);d.ellipse((x+10,y+10,x+25,y+25),fill=Y if invert else B)
        txt(x+48,y+1,'Záznamník',32,True)
    if t>=57:
        im.paste(BG,(0,0,W,H))
        brand(48,28)
        txt(1230,34,'Vyzkoušejte ho.',28,True,anchor='rt')
        # Browser-like frame with a stylized, independently drawn page.
        rr((77,92,1208,601),19,'#dadbd6')
        rr((72,87,1203,596),19,WHITE,B,2)
        d.ellipse((91,103,103,115),fill='#b9bab7')
        d.ellipse((110,103,122,115),fill='#b9bab7')
        d.ellipse((129,103,141,115),fill='#b9bab7')
        rr((160,96,1169,124),10,BG)
        txt(664,109,'zaznamnik.manena.info',20,True,anchor='mm')
        d.line((74,132,1201,132),fill='#dededa',width=2)
        vw,vh=1127,460
        scroll=ease((t-59)/4.3)
        zoom=ease((t-63.7)/2.3)
        cw=640+(420-640)*zoom; ch=cw*vh/vw
        cx=487+(488-487)*zoom
        cy=ch/2+(936-640*vh/vw)*scroll
        # The zoom centers the coffee row instead of cropping the site footer out of view.
        cy=(1-zoom)*cy+zoom*831
        x0=cx-cw/2; y0=max(0,min(936-ch,cy-ch/2))
        page=PAGE.transform((vw,vh),Image.Transform.EXTENT,tuple(v*3 for v in (x0,y0,x0+cw,y0+ch)),resample=Image.Resampling.BICUBIC)
        im.paste(page,(74,134))
        if t>=65.5:
            # Frame the button in the stylized mock-up. Grow the highlight in time with the zoom.
            sx=vw/cw; sy=vh/ch
            bx=(503-x0)*sx+74; by=(819-y0)*sy+134
            bw=116*sx; bh=31*sy
            alpha=ease((t-65.5)/.5)
            if alpha>0.15:
                pad=9+4*(1-alpha)
                rr((bx-pad,by-pad,bx+bw+pad,by+bh+pad),int(18+bh/2),None,'#b28700',5)
        if t<65.5:
            txt(640,628,'Na stránce sjeďte dolů.',29,True,anchor='mt')
        else:
            txt(640,616,'Záznamník k provozu kafe nepotřebuje.',30,True,anchor='mt')
            txt(640,659,'Jeho autor občas ano.',30,True,anchor='mt')
        return im
    if t>=54:
        d.rectangle((0,0,W,H),fill=Y)
        brand(526,95,True)
        txt(640,200,'Vyzkoušejte ho.',76,True,anchor='mt')
        rr((195,304,1085,400),18,B)
        txt(640,352,'zaznamnik.manena.info',55,True,WHITE,anchor='mm')
        txt(640,440,'Zdarma. Bez registrace. Přímo v prohlížeči.',28,True,anchor='mt')
        return im
    brand(48,35)
    txt(1230,40,'Jak nahrát přednášku',28,True,'#55565a','rt')
    rr((48,99,1232,680),20,BG)
    scenes=[
      (0,'intro','Připravte si přednášku','Otevřete přednášku v samostatné kartě. Přehrávání zatím pozastavte.'),
      (7,'setup','Nastavte Záznamník','Zvolte Pouze zvuk, detekci prvního zvuku, ukončení po tichu a automatické snímky. Vyberte kartu přednášky a povolte sdílení zvuku.'),
      (15,'wait','Nahrávání počká na zvuk','Spusťte přednášku. Záznamník začne nahrávat, až zaznamená první zvuk.'),
      (21,'record','Zvuk i klíčové snímky','Záznamník ukládá zvuk. Při výrazné a ustálené změně obrazu automaticky zachytí snímek.'),
      (34,'silence','Přednáška skončila','Po nastavené době ticha se záznam automaticky ukončí. Při dlouhých pauzách ve výkladu použijte raději časovač nebo ruční zastavení.'),
      (42,'export','Uložte dva soubory','Zvuk uložte ve WebM, případně ho převeďte do WAV. Snímky stáhněte jako PDF dříve, než zavřete kartu.'),
      (47,'ai','Od záznamu ke studijním podkladům','Zvuk a PDF vložte do Gemini Notebooku nebo jiného nástroje AI, který je podporuje. Můžete získat shrnutí, otázky nebo poznámky.'),
    ]
    start,phase,title,body=next(s for s in reversed(scenes) if t>=s[0])
    step=next(i+1 for i,s in enumerate(scenes) if s[0]==start)
    def window(x,name):
        rr((x+5,129+6,x+506+5,505+6),17,B)
        rr((x,129,x+506,505),17,WHITE,B,3)
        d.line((x,180,x+506,180),fill=B,width=3)
        for i in range(3):d.ellipse((x+15+i*19,148,x+26+i*19,159),fill=B)
        txt(x+84,145,name,22,True)
    if phase not in ('export','ai'):
        window(83,'Přednáška');window(691,'Záznamník')
        recording=phase=='record'; playing=recording or phase=='wait' and t>=19
        slide=0 if t<26 else 1 if t<30 else 2
        # Left window
        rr((98,195,574,447),12,P)
        txt(122,221,'Výuková prezentace',20,True)
        for i,line in enumerate(wrap(['Jak funguje počítač','Procesor a paměť','Ukládání dat'][slide],35,428,True)):
            txt(122,260+i*42,line,35,True)
        for i,h in enumerate(([22,54,34],[58,26,34],[22,42,66])[slide]):
            rr((122+i*89,421-h,200+i*89,421),5,'#c7a520' if i==(slide+1)%3 else B)
        rr((98,457,574,490),7,B)
        if playing:
            d.rectangle((112,465,116,481),fill=WHITE);d.rectangle((120,465,124,481),fill=WHITE)
        else:d.polygon([(112,464),(112,482),(126,473)],fill=WHITE)
        label='Přehrává se' if playing else 'Konec' if phase=='silence' else 'Pozastaveno'
        rr((139,471,410,478),3,'#666666')
        progress=max(0,min(1,(t-19)/15))
        if progress:rr((139,471,139+271*progress,478),3,Y)
        txt(558,473,label,17,True,WHITE,'rm')
        # arrow
        ax=620+int(4*math.sin(t*5)) if recording else 620
        c='#b28700' if recording else B
        d.polygon([(ax-16,307),(ax+18,307),(ax+18,293),(ax+46,319),(ax+18,345),(ax+18,331),(ax-16,331)],fill=c)
        # Right window
        rr((706,195,1182,282),10,B)
        status={'intro':'Připraveno','setup':'Sdílet zvuk karty','wait':'Čekám na zvuk','record':'Nahrávám zvuk','silence':'Ticho – čekám'}[phase]
        txt(720,204,status,19,True,Y)
        sec=max(0,math.floor((min(t,41)-21)*9))
        txt(720,232,f'00:{sec//60:02}:{sec%60:02}',33,True,WHITE)
        rr((913,248,1168,260),5,'#4d4e50')
        if recording:
            v=.45+.34*abs(math.sin(t*7))
            rr((913,248,913+255*v,260),5,Y)
        for i,label in enumerate(['Pouze zvuk','Začít až při prvním zvuku','Ukončit po 60 s ticha','Automatické snímky']):
            y=295+i*30
            checked=phase!='intro' and (phase!='setup' or t>=7.4+i*.5)
            rr((709,y,730,y+21),4,Y if checked else WHITE,Y if checked else '#898a86',2)
            if checked:d.line([(714,y+10),(718,y+15),(726,y+5)],fill=B,width=3)
            txt(741,y+1,label,20,True)
        n=0 if t<23 else 1 if t<27 else 2 if t<31 else 3
        for i in range(3):
            x=709+i*45
            rr((x,422,x+35,447),4,P if i<n else '#f7f7f4',B if i<n else '#d3d4d0',2)
            if i<n:d.line((x+5,440,x+29,440),fill='#d3ad1e',width=3)
        txt(850,425,'Snímky: '+str(n),19,True)
        rr((706,457,1182,490),7,'#ffe0dc' if phase in ('record','silence') else Y)
        txt(944,473,'Vybrat kartu a nahrávat' if phase in ('intro','setup') else 'Zastavit a uložit',19,True,anchor='mm')
        if phase=='silence':txt(640,516,'Čas v ukázce je zrychlený.',17,False,'#666666','mt')
    else:
        def file(x,y,name,ext,kind):
            rr((x+5,y+5,x+225+5,y+240+5),17,B)
            rr((x,y,x+225,y+240),17,WHITE,B,3)
            rr((x+18,y+18,x+207,y+127),10,P)
            if kind=='sound':
                for i,h in enumerate([20,34,58,87,53,31,20]):
                    xx=x+43+i*23;rr((xx,y+73-h/2,xx+9,y+73+h/2),4,B)
            else:
                rr((x+83,y+30,x+143,y+115),6,WHITE,B,3)
                for i in range(3):d.line((x+93,y+53+i*17,x+133,y+53+i*17),fill=B,width=3)
            txt(x+112,y+155,name,29,True,anchor='mt')
            txt(x+112,y+199,ext,23,True,anchor='mt')
        if phase=='export':
            file(380,193,'Zvuk','WebM / WAV','sound');file(655,193,'Snímky','PDF','pdf')
        else:
            file(145,193,'Zvuk','WebM / WAV','sound');file(410,193,'Snímky','PDF','pdf')
            d.polygon([(675,304),(722,304),(722,290),(750,318),(722,346),(722,332),(675,332)],fill=B)
            rr((780,232,1140,402),17,Y,B,3)
            txt(960,270,'Gemini Notebook',29,True,anchor='mt')
            txt(960,315,'nebo další nástroj AI',24,True,anchor='mt')
    d.ellipse((83,546,147,610),fill=Y)
    txt(115,578,str(step),40,True,anchor='mm')
    txt(168,550,title,34,True)
    for i,line in enumerate(wrap(body,24,1028)):
        txt(168,601+i*31,line,24)
    # fill progress as a discreet timeline
    rr((48,699,1232,705),3,'#e1e1dc')
    if t>0:rr((48,699,48+1184*min(t/54,1),705),3,Y)
    return im

if __name__=='__main__':
    times=[0,8,16,24,36,43,50,73]
    if 'preview' in sys.argv:
        sheet=Image.new('RGB',(1280,1440),WHITE)
        for i,t in enumerate(times):sheet.paste(frame(t).resize((640,360)),((i%2)*640,(i//2)*360))
        sheet.save(Path(__file__).resolve().parent/'preview.jpg')
    else:
        fps=15; duration=74
        out=str(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/'build'/'Zaznamnik-jak-nahrat-prednasku.mp4')
        Path(out).parent.mkdir(parents=True,exist_ok=True)
        ff=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(fps),'-i','-','-vf','fps=30','-c:v','libx264','-threads','3','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
        last=None; raw=None
        for i in range(duration*fps):
            t=i/fps
            if t<21 or 34<=t<54: key=round(t*3)/3
            elif 54<=t<57:key=54
            elif t>=66:key=66
            else:key=t
            if key!=last:raw=frame(key).tobytes();last=key
            ff.stdin.write(raw)
            if i%(fps*10)==0:print('seconds',t,flush=True)
        ff.stdin.close();assert ff.wait()==0
