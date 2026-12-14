"""Build the whitepaper from manuscript.md. Usage: python3 build.py [target.pdf]
Requires ReportLab. The exact release uses the Georgia and Arial families on macOS.
For another host, point PAPER_FONTS at a directory with these fonts, or use
the default ReportLab Vera fallback (spacing can differ).
"""
from pathlib import Path
import os,re,csv,sys,math,html,unicodedata,reportlab
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

root=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else root/'When-Should-an-AI-Reconsider-Its-Silence-v8.1.pdf'
fonts=Path(os.environ.get('PAPER_FONTS','/System/Library/Fonts/Supplemental'))
for key,name,vera in [('g','Georgia','Vera'),('gb','Georgia Bold','VeraBd'),('gi','Georgia Italic','VeraIt'),('s','Arial','Vera'),('sb','Arial Bold','VeraBd'),('si','Arial Italic','VeraIt')]:
    f=fonts/(name+'.ttf')
    if not f.exists():
        fallback={'g':'/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf','gb':'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf','gi':'/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf','s':'/usr/share/fonts/truetype/croscore/Arimo-Regular.ttf','sb':'/usr/share/fonts/truetype/croscore/Arimo-Bold.ttf','si':'/usr/share/fonts/truetype/croscore/Arimo-Italic.ttf'}
        f=Path(fallback[key])
    if not f.exists():f=Path(reportlab.__file__).parent/'fonts'/(vera+'.ttf')
    fm.registerFont(TTFont(key,str(f)))
for key in 'gs':
    fm.registerFontFamily(key,normal=key,bold=key+'b',italic=key+'i',boldItalic=key+'b')
W,H=A4
M=47
A=W-2*M
ink='#102F3E'
body='#1C3441'
teal='#006C62'
deep='#07564F'
steel='#3F5F6B'
orange='#AB471F'
pale='#E8F4F1'
mist='#F1F5F6'
rule='#C4D6D6'
white='#FFFFFF'
c=Canvas(str(out),pagesize=A4,pageCompression=1)
c.setAuthor('Deniz Rovcanin')
c.setTitle('When Should an AI Reconsider Its Silence?')
c.setSubject('Selective Revalidation and the Cost of Timely Intervention in AI Agents. Independent research whitepaper, version 8.1, 14 December 2026.')
c.setKeywords('AI agents, mixed initiative, incremental computation, evidence freshness, deadlines')
c.setCreator('Deniz Rovcanin | Whitepaper v8.1')
c.showOutline()
source=(root/'manuscript.md').read_text(encoding='utf8')
assert unicodedata.is_normalized('NFC',source)
parts=source.split('\n---\n')
assert len(parts)==17
def color(x):return colors.HexColor(x)
def draw(x,y,t,ft='s',sz=10,cl=ink,align='l',maxw=None):
    if not render:return
    if maxw:
        sz=min(sz,sz*maxw/max(1,fm.stringWidth(t,ft,sz)))
    width=fm.stringWidth(t,ft,sz)
    edges={'l':(x,x+width),'c':(x-width/2,x+width/2),'r':(x-width,x)}[align]
    assert edges[0]>=M-1.5 and edges[1]<=W-M+1.5, (p,edges,t)
    c.setFillColor(color(cl));c.setFont(ft,sz)
    {'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[align](x,H-y,t)
def block(x,y,w,h,fill):
    if render:
        c.setFillColor(color(fill));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def line(x,y,x1,y1,col=rule,width=.7):
    if render:
        c.setStrokeColor(color(col));c.setLineWidth(width);c.line(x,H-y,x1,H-y1)
def dot(x,y,r,col):
    if render:
        c.setFillColor(color(col));c.circle(x,H-y,r,stroke=0,fill=1)
def fmt(t):
    s=html.escape(t,quote=False)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)',r'<a color="'+teal+r'" href="\2">\1</a>',s)
    s=re.sub(r'\[([0-9,]+)\]',r'<a href="#sources" color="'+teal+r'"><b>[\1]</b></a>',s)
    return s
def para(y,t,ft='g',sz=11.1,lead=15.7,col=body,x=M,w=A,measure=False):
    style=ParagraphStyle('text',fontName=ft,fontSize=sz*F,leading=lead*F,textColor=color(col),splitLongWords=False,allowWidows=0)
    obj=Paragraph(fmt(t),style)
    _,h=obj.wrap(w,1024)
    if render and not measure:obj.drawOn(c,x,H-y-h)
    return y+h
def table(y,t):
    data=[[a.strip() for a in row.strip('|').split('|')] for row in t.splitlines()]
    align=['r' if sep.endswith(':') else 'l' for sep in data.pop(1)]
    widths={2:[64,174,263],4:[76,123,302],5:[93,68,75,81,87,97],6:[114,95,117,79,96],7:[95,70,105,121,110],10:[141,137,100,123],11:[124,177,90,110],12:[165,155,181],14:[100,62,62,62,62,62,91],15:[[131,85,97,97,91],[77,106,95,92,131]]}
    ww=widths[p]
    if p==15:ww=ww[0 if len(data)==3 else 1]
    assert len(ww)==len(align)
    ww=[a*A/sum(ww) for a in ww]
    for j,row in enumerate(data):
        assert len(ww)==len(row),(row,ww)
        emph=(p,j) in ((6,2),(7,1),(10,5),(11,4),(14,3))
        bg=teal if j==0 else pale if emph else (mist if j%2 else white)
        fsize=(9.5 if j==0 else 10.1)*F
        rh=(25.6 if p!=7 else 23.5)*F
        block(M,y,A,rh,bg)
        x=M
        for i,(t,w,a) in enumerate(zip(row,ww,align)):
            ft='sb' if j==0 or i==0 or emph else 's'
            if p==14 and i!=0:a='c'
            xx={'l':x+7,'r':x+w-7,'c':x+w/2}[a]
            draw(xx,y+rh/2+.33*fsize,t,ft,fsize,white if not j else deep if emph else ink,a,w-12)
            x+=w
        y+=rh
    line(M,y,W-M,y)
    return y+5*F
def figure(y,which):
    if which=='opening':
        h=164*F
        if not render:return y+h+5
        block(M,y,A,h,mist)
        def pos(ms):
            return M+102+(A-127)*(math.log10(ms)+2)/4.5
        for k,v in enumerate((.01,.1,1,10,100)):
            x=pos(v)
            line(x,y+27*F,x,y+139*F,rule,.55)
            draw(x,y+153*F,str(v),'s',8.8*F,steel,'c')
        draw(W-M-10,y+153*F,'ms','sb',8.5*F,steel,'r')
        for x,col,label in ((M+105,teal,'Eager'),(M+192,orange,'Deferred')):
            dot(x,y+14*F,3.3*F,col)
            draw(x+9,y+17*F,label,'sb',9.4*F,col)
        draw(M+10,y+17*F,'First offer','sb',9.1*F,ink)
        with (root.parent/'experiments/opening_times.csv').open() as f:
            data=[v for v in csv.DictReader(f) if v['step']=='6']
        assert len(data)==6
        for i,(r,name) in enumerate(zip(data,('Migration','Release','Cloud cost','Architecture','Incident','Handoff'))):
            yy=y+(36+i*18.9)*F
            l,r=pos(float(r['full_ms'])),pos(float(r['selective_ms']))
            draw(M+10,yy+3,name,'s',9.35*F)
            line(l,yy,r,yy,'#8AA6AE',1.4)
            dot(l,yy,3.5*F,teal);dot(r,yy,3.5*F,orange)
    elif which=='coverage':
        h=126*F
        if not render:return y+h+5
        block(M,y,A,h,mist)
        draw(M+10,y+16*F,'Check start','sb',9*F,ink)
        draw(M+106,y+16*F,'Possible time of failure covered by this check','sb',9.4*F,ink)
        for j in range(5):
            x=M+106+(A-129)*j/4
            line(x,y+24*F,x,y+103*F,rule,.75)
            draw(x,y+117*F,str(4+j*5),'sb',9.3*F,steel,'c')
            if j<4:
                yy=y+(33+j*20)*F
                draw(M+11,yy+3,'s = '+str(2+5*j),'s',9.6*F,ink)
                xx=M+106+(A-129)*(j+1)/4
                col=[teal,orange,teal,orange][j]
                line(x,yy,xx,yy,col,4.2*F)
                dot(x,yy,3.7*F,col);dot(xx,yy,3.7*F,col)
    elif which=='work':
        h=122*F
        if not render:return y+h+5
        block(M,y,A,h,mist)
        with (root.parent/'experiments/variation.csv').open() as f:
            rows={(r['policy'],r['reset']):float(r['mean_checks']) for r in csv.DictReader(f)}
        for j,name in enumerate(['Stable A','Changed A']):
            x=M+116+186*j
            draw(x,y+16*F,name,'sb',9.7*F,teal if j==0 else orange)
            for i,(k,label) in enumerate(zip(['reactive','nominal','shifted','upper'],['Reactive','Nominal','Shifted','Upper bounds'])):
                yy=y+(33+23*i)*F
                if j==0:draw(M+10,yy+3,label,'sb',9.5*F,ink)
                v=rows[k,str(j)]
                block(x,yy-4.5*F,126,9*F,'#DBE6E7')
                block(x,yy-4.5*F,126*v/4,9*F,teal if j==0 else orange)
                draw(x+162,yy+3,f'{v:.3f}','s',9.6*F,ink,'r')
    else:raise ValueError(which)
    return y+h+5


def render_page(page):
    content=page.strip().split('\n\n')
    title=content.pop(0).splitlines()
    heading=title[-1][2:]
    if render:
        c.bookmarkPage('sources' if p==17 else 'p'+str(p))
        c.addOutlineEntry(heading,'sources' if p==17 else 'p'+str(p),0,False)
    block(M,32,19,3,teal)
    draw(M+26,36,'INDEPENDENT RESEARCH WHITEPAPER' if p==1 else 'WHEN SHOULD AN AI RECONSIDER ITS SILENCE?','sb',8.3,deep)
    draw(W-M,36,'VERSION 8.1' if p==1 else 'Deniz Rovcanin','sb',9,deep,'r')
    if p==1:
        draw(M,92,heading,'gb',27,ink,'l',A)
        draw(M,119,content.pop(0).strip('*'),'s',14.8,steel,'l',A)
        content.pop(0)
        draw(M,157,'Deniz Rovcanin','sb',12,deep)
        draw(W-M,157,'14 December 2026','s',11,steel,'r')
        line(M,170,W-M,170,teal,1)
        y=186
    else:
        line(M,47,W-M,47)
        section=title[0][5:-4].upper()
        draw(M,72,f'{p-1:02}     /     '+section,'sb',9.4,teal)
        draw(M,103,heading,'gb',22.2,ink,'l',A)
        y=117
    for ix,b in enumerate(content):
        if b.startswith('## '):
            y+=3*F
            draw(M,y+13*F,b[3:],'sb',14.1*F,ink,'l',A)
            y+=22*F
        elif b.startswith('<!-- figure:'):
            y=figure(y+2,b[12:-4])
        elif b.startswith('|'):
            y=table(y+2,b)
        elif b.startswith('> '):
            fs,ld=(15.3,21) if p==1 else (11.5,16.3)
            tip=b[2:]
            h=para(0,tip,'g' if p==1 else 'sb',fs,ld,deep,x=M+14,w=A-28,measure=True)
            block(M,y,A,h+21*F,pale)
            block(M,y,3,h+21*F,teal)
            y=para(y+10*F,tip,'g' if p==1 else 'sb',fs,ld,deep,x=M+14,w=A-28)+21*F
        elif b.startswith('**') and b.endswith('**'):
            eq=b[2:-2]
            block(M,y,A,32*F,mist)
            draw(W/2,y+21*F,eq,'gb',12.6*F,deep,'c',A-24)
            y+=39*F
        elif b.startswith('*') and b.endswith('*'):
            y=para(y,b[1:-1],'s',9.65,12.9,steel)+9*F
        elif b.startswith(chr(96)*3):
            lines=b.splitlines()[1:-1]
            block(M,y,A,(17+15*len(lines))*F,mist)
            for n,t in enumerate(lines):
                if p==16:
                    draw(M+13,y+(18+n*15)*F,t,'sb',10.3*F,ink,'l',A-20)
                else:
                    draw(M+12,y+(18+n*15)*F,str(n+1),'sb',9*F,teal)
                    draw(M+30,y+(18+n*15)*F,t,'s',10.25*F,ink,'l',A-40)
            y+=(26+15*len(lines))*F
        elif p==17:
            num,txt=b.split(' ',1)
            draw(M,y+8*F,num,'sb',9.3*F,deep)
            y=para(y,txt,'s',9.65,12.3,ink,x=M+26,w=A-26)+6.5*F
        else:
            y=para(y,b,'g',11.15,15.95,body)+10.3*F
    line(M,792,W-M,792)
    draw(M,811,'DENIZ ROVCANIN     /     VERSION 8.1     /     DECEMBER 2026','sb',8,steel)
    draw(W-M,811,f'{p}   /   {len(parts)}','sb',9,deep,'r')
    return y
for p,page in enumerate(parts,1):
    render=False
    for j in range(108,80,-1):
        F=j/100
        y=render_page(page)
        if y<=781:break
    render=True
    y=render_page(page)
    print(f'p{p:02} scale={F:.2f} end={round(y)}')
    assert y<=782
    c.showPage()
c.save()

