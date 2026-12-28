"""Mice 艺术图标：白底上的水彩色块加细墨线。"""
INK='#2a2a2e'
ROSE,OCHRE,SAGE,INDIGO,PLUM,TERRA,SKY='#d9818a','#e3ad45','#7fa387','#4f6d9e','#8d6f9c','#cf7350','#86b6cf'
def w(d,c,a=.72): return f'<path d="{d}" fill="{c}" fill-opacity="{a}" stroke="{c}" stroke-opacity=".55" stroke-width="1.4" filter="url(#w)"/>'
def dot(x,y,r,c,a=.72): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" fill-opacity="{a}" stroke="{c}" stroke-opacity=".55" stroke-width="1.4" filter="url(#w)"/>'
def ink(d,s=2): return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{s}" stroke-linecap="round" stroke-linejoin="round" filter="url(#i)"/>'
def rect(x,y,a,b): return f'M{x} {y}h{a}v{b}h{-a}Z'
ART={
'files':w('M20 34h22l6 7h30v34H22Z',OCHRE)+w('M26 46h56l-8 32H20Z',TERRA,.55)+ink('M19 76V31h23l7 8h30v8'),
'browser':dot(48,52,27,INDIGO,.6)+w('M30 38q16-14 24 2q-2 14-18 8ZM56 58q18-6 16 10q-10 14-18 2Z',SAGE)+ink('M22 62C4 78 40 70 66 52S92 26 70 34'),
'terminal':w(rect(20,26,60,50),INDIGO,.85)+dot(68,66,15,PLUM,.6)+ink('M32 40l12 10l-12 10M50 64h18',3),
'mail':w('M18 32h64v40H18Z',SKY)+w('M18 32l32 26l32-26Z',ROSE,.6)+ink('M18 32h64v40H18ZM18 32l32 26l32-26'),
'music':dot(36,68,15,PLUM)+dot(66,60,13,ROSE)+ink('M48 68V28l30-8v40M48 38l30-8',2.6),
'photos':dot(66,34,12,OCHRE)+w('M14 76L40 40l20 36Z',SAGE)+w('M42 76l22-28l22 28Z',INDIGO,.6)+ink('M14 77h72'),
'settings':dot(42,46,22,SAGE)+dot(62,62,17,OCHRE,.65)+ink('M42 34a12 12 0 1 0 .1 0M42 20v8M42 64v8M16 46h8M60 46h8M62 57a5 5 0 1 0 .1 0'),
'store':w('M24 40h52l-4 40H28Z',TERRA)+dot(60,62,13,OCHRE,.65)+ink('M38 48V34q12-22 24 0v14'),
'calendar':w(rect(22,28,56,50),'#e9e2d4')+w(rect(22,28,56,15),ROSE,.9)+dot(60,62,9,INDIGO,.65)+ink('M36 21v13M64 21v13M32 55h16M32 66h10'),
'notes':w('M24 20h50v60H24Z',OCHRE,.45)+dot(64,66,14,ROSE,.5)+ink('M34 34h30M34 45h30M34 56h18M58 78l26-34'),
'calculator':w(rect(27,18,46,64),SAGE)+w(rect(34,26,32,15),'#ffffff',.9)+dot(40,56,5,INK,.8)+dot(60,56,5,TERRA,.9)+dot(40,70,5,INDIGO,.9)+dot(60,70,5,INK,.8),
'camera':w(rect(18,34,64,42),PLUM,.6)+dot(50,55,17,SKY,.9)+ink('M34 34l6-9h20l6 9M50 45a10 10 0 1 0 .1 0'),
'video':w(rect(18,28,64,46),TERRA)+dot(68,40,13,OCHRE,.65)+ink('M42 40l22 12l-22 12Z',2.6),
'document':w('M28 18h32l14 14v50H28Z',SKY,.45)+dot(42,62,15,ROSE,.45)+ink('M28 18h32l14 14v50H28ZM60 18v14h14M38 44h24M38 56h24'),
'help':dot(50,50,29,OCHRE,.6)+ink('M39 40q2-14 14-12q12 4 4 14q-7 5-7 13M50 68v2',3.4),
'clock':dot(50,50,29,SKY,.55)+dot(64,34,11,ROSE,.6)+ink('M50 28v22l15 10',2.8),
'monitor':w(rect(18,24,64,46),INDIGO,.45)+ink('M22 52h14l8-20l12 28l8-14h14M38 80h24M50 70v10'),
'update':dot(50,50,28,SAGE,.6)+ink('M70 42a22 22 0 1 0 2 16M72 26v18H54',3),
'writer':w('M26 18h48v64H26Z',INDIGO,.4)+ink('M36 32h28M36 43h28M36 54h18')+w('M56 76l20-34l8 4l-20 34l-10 4Z',TERRA,.8),
'calc':w(rect(20,24,60,52),SAGE,.5)+w(rect(20,24,60,13),SAGE,.95)+ink('M20 50h60M20 63h60M42 37v39M60 37v39',1.6),
'impress':w(rect(18,24,64,42),TERRA,.55)+dot(40,44,12,OCHRE,.75)+ink('M18 24h64M50 66v14M36 82h28M58 40h16M58 50h12'),
'draw':dot(38,38,17,ROSE)+dot(62,42,17,OCHRE,.6)+dot(50,62,17,INDIGO,.55)+ink('M22 82Q40 66 80 20'),
'network':dot(50,66,13,INDIGO)+w('M20 44q30-30 60 0l-8 8q-22-20-44 0Z',SKY,.8)+ink('M35 57q15-13 30 0'),
'language':dot(40,44,23,PLUM,.55)+dot(62,58,21,SKY,.6)+ink('M30 36h22M41 30v6M33 56q14-8 16-20M52 68l10-24l10 24M56 60h12'),
}
# (关键字, 图形名)，按顺序匹配应用 ID
MATCH=[(('nautilus','nemo'),'files'),(('firefox','chrom','epiphany','browser','edge'),'browser'),(('terminal','ptyxis','console'),'terminal'),
 (('thunderbird','evolution','geary','mail'),'mail'),(('rhythmbox','music'),'music'),(('loupe','eog','shotwell','photos','image'),'photos'),
 (('gnome.settings','control-center'),'settings'),(('software-properties','update','upgrade'),'update'),(('software','snap-store','app-center'),'store'),
 (('calendar',),'calendar'),(('texteditor','gedit','text-editor'),'notes'),(('calculator',),'calculator'),(('snapshot','cheese','camera'),'camera'),
 (('totem','videos','vlc'),'video'),(('writer',),'writer'),(('libreoffice-calc',),'calc'),(('impress',),'impress'),(('draw','gimp','inkscape','paint'),'draw'),
 (('evince','papers','document','libreoffice'),'document'),(('yelp','help'),'help'),(('clocks',),'clock'),(('monitor','sysprof','power-statistics'),'monitor'),
 (('nm-connection','network','remmina'),'network'),(('language',),'language')]
def fallback(ident):
    """没有专属图形的应用：两团水彩加首字母，颜色按应用区分。"""
    name=ident.removesuffix('.desktop').split('.')[-1].split('_')[-1]
    ch=next((c for c in name.upper() if c.isalnum()),'M')
    cols=[ROSE,OCHRE,SAGE,INDIGO,PLUM,TERRA,SKY]; n=sum(map(ord,ident))
    return (dot(42,44,25,cols[n%7],.62)+dot(60,60,21,cols[(n+3)%7],.55)
            +f'<text x="50" y="64" text-anchor="middle" font-family="serif" font-style="italic" font-size="42" fill="{INK}">{ch}</text>')
def match(ident):
    low=ident.lower()
    return next((ART[a] for keys,a in MATCH if any(k in low for k in keys)), None) or fallback(ident)
def tile(body):
    def filt(i,freq,scale): return (f'<filter id="{i}" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="3" result="n"/>'
        f'<feDisplacementMap in="SourceGraphic" in2="n" scale="{scale}" xChannelSelector="R" yChannelSelector="G"/></filter>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 100 100">'+filt('w','.07',7)+filt('i','.05',1.5)+
      f'<rect x="4" y="4" width="92" height="92" rx="23" fill="#ffffff" stroke="#e3e3e1" stroke-width="1.2"/>{body}</svg>')
