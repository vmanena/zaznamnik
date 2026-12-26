from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,subprocess,sys
S=1.5; W,H=1080,1920
B='#18191c';Y='#ffda38';BG='#f6f6f2';P='#fff2b7';WHITE='#ffffff'
FONT=Path(__file__).resolve().parent/'fonty'
PAGE=Image.open(Path(__file__).parent/'stylized-page.png').convert('RGB')
fonts={}
def f(size,bold=False):
    k=(size,bold)
    if k not in fonts:fonts[k]=ImageFont.truetype(str(FONT/('Inter_700Bold.ttf' if bold else 'Inter_400Regular.ttf')),round(size*S))
    return fonts[k]
def ease(v):
    v=max(0,min(1,v));return v*v*(3-2*v)
def frame(t):
    im=Image.new('RGB',(W,H),WHITE);d=ImageDraw.Draw(im)
    def coords(a):return tuple(round(x*S) for x in a)
    def txt(x,y,text,size=24,bold=False,fill=B,anchor='lt'):
        d.text(coords((x,y)),text,font=f(size,bold),fill=fill,anchor=anchor)
    def rr(box,r,fill,outline=None,w=1):
        d.rounded_rectangle(coords(box),round(r*S),fill,outline,max(1,round(w*S)))
    def rect(box,fill):d.rectangle(coords(box),fill=fill)
    def ell(box,fill):d.ellipse(coords(box),fill=fill)
    def line(points,fill=B,w=1):d.line([coords(p) for p in points],fill=fill,width=max(1,round(w*S)))
    def poly(points,fill=B):d.polygon([coords(p) for p in points],fill=fill)
    def wrap(s,size,maxw,bold=False):
        rows=[];row=''
        for word in s.split():
            test=(row+' '+word).strip()
            if d.textlength(test,font=f(size,bold))>maxw*S and row:rows.append(row);row=word
            else:row=test
        rows.append(row);return rows
    def brand(x,y,invert=False):
        ell((x,y,x+36,y+36),B if invert else Y);ell((x+10,y+10,x+26,y+26),Y if invert else B)
        txt(x+48,y+1,'Záznamník',33,True)
    cx=334
    def arrow(y,color=B,tick=0):
        y+=tick;poly([(cx-11,y),(cx+11,y),(cx+11,y+20),(cx+25,y+20),(cx,y+44),(cx-25,y+20),(cx-11,y+20)],color)
    def window(x,y,w,h,name):
        rr((x+5,y+5,x+w+5,y+h+5),14,B);rr((x,y,x+w,y+h),14,WHITE,B,2.5)
        line([(x,y+43),(x+w,y+43)],B,2.5)
        for i in range(3):ell((x+15+i*15,y+16,x+24+i*15,y+25),B)
        txt(x+73,y+10,name,23,True)
    if t>=57:
        im.paste(BG,(0,0,W,H))
        brand(48,85)
        txt(48,150,'Vyzkoušejte ho.',40,True)
        scroll=ease((t-59)/4.3);zoom=ease((t-63.7)/2.3)
        x,y,w,h=48,229+90*zoom,575,616-286*zoom
        rr((x+6,y+6,x+w+6,y+h+6),17,B);rr((x,y,x+w,y+h),17,WHITE,B,2.5)
        for i in range(3):ell((x+14+i*13,y+15,x+22+i*13,y+23),'#b9bab7')
        rr((x+61,y+8,x+w-12,y+36),8,BG)
        txt(x+61+(w-73)/2,y+22,'zaznamnik.manena.info',18,True,anchor='mm')
        line([(x,y+43),(x+w,y+43)],B,2)
        vw,vh=w-4,h-47
        cw=600+(420-600)*zoom;ch=cw*vh/vw
        center=487+(488-487)*zoom
        x0=center-cw/2
        y0=(936-600*569/571)*scroll
        y0=(1-zoom)*y0+zoom*(936-ch)
        page=PAGE.transform(coords((vw,vh)),Image.Transform.EXTENT,tuple(v*3 for v in (x0,y0,x0+cw,y0+ch)),resample=Image.Resampling.BICUBIC)
        im.paste(page,coords((x+2,y+45)))
        if t>=65.5:
            scale=vw/cw;bx=x+2+(503-x0)*scale;by=y+45+(819-y0)*scale
            bw=116*scale;bh=31*scale
            rr((bx-7,by-7,bx+bw+7,by+bh+7),int(bh/2+7),None,'#b28700',4)
            # A large standalone copy of the exact stylized button, matching the desktop version.
            rr((119,727,549,795),34,P,B,2)
            rr((139,746,161,766),6,WHITE,B,2);d.arc(coords((156,747,170,763)),-90,90,fill=B,width=3)
            line([(136,772),(173,772)],B,2)
            txt(358,760,'Kupte mi kafe',31,True,anchor='mm')
            txt(cx,840,'Záznamník k provozu kafe',27,True,anchor='mt')
            txt(cx,876,'nepotřebuje. Jeho autor občas ano.',26,True,anchor='mt')
        else:
            txt(cx,901,'Na stránce sjeďte dolů.',29,True,anchor='mt')
        return im
    if t>=54:
        rect((0,0,720,1280),Y)
        brand(220,210,True)
        txt(cx,325,'Vyzkoušejte ho.',53,True,anchor='mt')
        rr((42,440,628,532),16,B)
        txt(cx,486,'zaznamnik.manena.info',38,True,WHITE,anchor='mm')
        txt(cx,601,'Zdarma. Bez registrace.',32,True,anchor='mt')
        txt(cx,651,'Přímo v prohlížeči.',32,True,anchor='mt')
        return im
    brand(48,83)
    txt(48,139,'Jak nahrát přednášku',30,True,'#55565a')
    scenes=[
      (0,'intro','Připravte si přednášku','Otevřete přednášku v samostatné kartě. Přehrávání zatím pozastavte.'),
      (7,'setup','Nastavte Záznamník','Zvolte Pouze zvuk, detekci zvuku, ukončení po tichu a automatické snímky. Vyberte kartu a povolte sdílení zvuku.'),
      (15,'wait','Nahrávání počká na zvuk','Spusťte přednášku. Záznamník začne nahrávat, až zaznamená první zvuk.'),
      (21,'record','Zvuk i klíčové snímky','Záznamník ukládá zvuk a při výrazné, ustálené změně obrazu zachytí snímek.'),
      (34,'silence','Přednáška skončila','Po nastavené době ticha se záznam ukončí. Při dlouhých pauzách raději použijte časovač nebo ruční zastavení.'),
      (42,'export','Uložte dva soubory','Zvuk uložte jako WebM nebo WAV. Snímky stáhněte jako PDF před zavřením karty.'),
      (47,'ai','Od záznamu ke studiu','Zvuk a PDF vložte do Gemini Notebooku nebo jiného nástroje AI, který je podporuje. Získáte třeba shrnutí nebo otázky.'),
    ]
    step, (_,phase,title,body)=next((i+1,s) for i,s in reversed(list(enumerate(scenes))) if t>=s[0])
    rr((34,190,643,1061),18,BG)
    ell((51,208,104,261),Y);txt(77.5,235,str(step),35,True,anchor='mm')
    txt(119,217,title,29,True)
    for i,ln in enumerate(wrap(body,22,555)):txt(53,278+i*29,ln,22)
    if phase not in ('export','ai'):
        recording=phase=='record';playing=recording or phase=='wait' and t>=19
        slide=0 if t<26 else 1 if t<30 else 2
        window(52,381,568,221,'Přednáška')
        rr((64,435,608,551),9,P)
        txt(80,444,'Výuková prezentace',18,True)
        txt(80,475,['Jak funguje počítač','Procesor a paměť','Ukládání dat'][slide],28,True)
        for i,hh in enumerate(([9,24,16],[28,14,16],[9,20,30])[slide]):
            rr((81+i*75,543-hh,143+i*75,543),4,'#c7a520' if i==(slide+1)%3 else B)
        rr((64,560,608,590),6,B)
        if playing:rect((78,567,81,583),WHITE);rect((85,567,88,583),WHITE)
        else:poly([(77,566),(77,584),(91,575)],WHITE)
        rr((102,572,450,579),3,'#666666')
        progress=max(0,min(1,(t-19)/15))
        if progress:rr((102,572,102+348*progress,579),3,Y)
        txt(596,575,'Přehrává se' if playing else 'Konec' if phase=='silence' else 'Pozastaveno',16,True,WHITE,'rm')
        arrow(610,'#b28700' if recording else B,2*math.sin(t*5) if recording else 0)
        window(52,660,568,373,'Záznamník')
        rr((64,714,608,797),9,B)
        status={'intro':'Připraveno','setup':'Sdílet zvuk karty','wait':'Čekám na zvuk','record':'Nahrávám zvuk','silence':'Ticho – čekám'}[phase]
        txt(78,725,status,20,True,Y)
        sec=max(0,math.floor((min(t,41)-21)*9));txt(78,753,f'00:{sec//60:02}:{sec%60:02}',33,True,WHITE)
        rr((307,770,594,779),4,'#4d4e50')
        if recording:rr((307,770,307+287*(.45+.34*abs(math.sin(t*7))),779),4,Y)
        for i,label in enumerate(['Pouze zvuk','Začít až při prvním zvuku','Ukončit po 60 s ticha','Automatické snímky']):
            y=807+i*30;checked=phase!='intro' and (phase!='setup' or t>=7.4+i*.5)
            rr((69,y,89,y+20),4,Y if checked else WHITE,Y if checked else '#898a86',2)
            if checked:line([(73,y+10),(77,y+15),(85,y+4)],B,2.5)
            txt(100,y,label,21,True)
        n=0 if t<23 else 1 if t<27 else 2 if t<31 else 3
        for i in range(3):
            x=70+i*43
            rr((x,932,x+34,954),4,P if i<n else '#f7f7f4',B if i<n else '#d3d4d0',1.5)
            if i<n:line([(x+5,948),(x+29,948)],'#d3ad1e',2)
        txt(209,932,'Snímky: '+str(n),20,True)
        rr((64,965,608,1018),7,'#ffe0dc' if phase in ('record','silence') else Y)
        txt(336,992,'Vybrat kartu a nahrávat' if phase in ('intro','setup') else 'Zastavit a uložit',22,True,anchor='mm')
        if phase=='silence':txt(cx,1041,'Čas v ukázce je zrychlený.',16,False,'#666666','mt')
    else:
        def file(x,y,name,ext,kind):
            rr((x+5,y+5,x+244+5,y+257+5),15,B)
            rr((x,y,x+244,y+257),15,WHITE,B,2.5)
            rr((x+18,y+18,x+226,y+142),10,P)
            if kind=='sound':
                for i,hh in enumerate([20,34,58,87,53,31,20]):
                    xx=x+52+i*22;rr((xx,y+80-hh/2,xx+9,y+80+hh/2),4,B)
            else:
                rr((x+89,y+32,x+155,y+124),7,WHITE,B,3)
                for i in range(3):line([(x+101,y+57+i*18),(x+143,y+57+i*18)],B,3)
            txt(x+122,y+165,name,30,True,anchor='mt')
            txt(x+122,y+209,ext,24,True,anchor='mt')
        fy=540 if phase=='export' else 440
        file(76,fy,'Zvuk','WebM / WAV','sound');file(349,fy,'Snímky','PDF','pdf')
        if phase=='ai':
            arrow(729)
            rr((76,806,593,950),16,Y,B,3);txt(cx,839,'Gemini Notebook',34,True,anchor='mt');txt(cx,888,'nebo další nástroj AI',27,True,anchor='mt')
    rr((34,1081,643,1089),4,'#e1e1dc')
    if t>0:rr((34,1081,34+609*min(t/54,1),1089),4,Y)
    return im

if __name__=='__main__':
    times=[0,8,16,24,36,43,50,54,57,62,66,73]
    if 'preview' in sys.argv:
        sheet=Image.new('RGB',(270*4,480*3),WHITE)
        for i,t in enumerate(times):sheet.paste(frame(t).resize((270,480)),((i%4)*270,(i//4)*480))
        sheet.save(Path(__file__).resolve().parent/'vertical-preview.jpg')
    else:
        fps=15;duration=74
        out=str(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent/'build'/'Zaznamnik-jak-nahrat-prednasku-Shorts.mp4')
        Path(out).parent.mkdir(parents=True,exist_ok=True)
        ff=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(fps),'-i','-','-vf','fps=30','-c:v','libx264','-threads','4','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
        last=None;raw=None
        for i in range(duration*fps):
            t=i/fps
            if t<21 or 34<=t<54:key=round(t*3)/3
            elif 54<=t<57:key=54
            elif t>=66:key=66
            else:key=t
            if key!=last:raw=frame(key).tobytes();last=key
            ff.stdin.write(raw)
            if i%(fps*10)==0:print('seconds',t,flush=True)
        ff.stdin.close();assert ff.wait()==0
