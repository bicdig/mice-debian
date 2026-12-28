"""Mice 软陶图标：有厚度的彩色图形，衬一块形状各异的白底。"""
import hashlib
def R(x,y,w,h,r): return f'M{x+r} {y}H{x+w-r}Q{x+w} {y} {x+w} {y+r}V{y+h-r}Q{x+w} {y+h} {x+w-r} {y+h}H{x+r}Q{x} {y+h} {x} {y+h-r}V{y+r}Q{x} {y} {x+r} {y}Z'
def C(x,y,r): return f'M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z'
SHAPES=[C(50,50,46), R(5,10,90,80,40),
 'M50 6C80 4 97 24 94 50C97 80 76 96 48 94C18 97 3 76 6 50C3 22 22 8 50 6Z',
 R(3,14,94,72,28), R(13,4,74,92,22),
 'M50 4Q58 4 66 9L84 19Q93 25 93 36V64Q93 75 84 81L66 91Q58 96 50 96Q42 96 34 91L16 81Q7 75 7 64V36Q7 25 16 19L34 9Q42 4 50 4Z']
YEL,ORG,RED,GRN,BLU,PUR,GRY,DRK,WHT,CRM,PAL='#f8cf78','#e9b060','#e07370','#8bca88','#6aabe6','#b59ada','#bcc1ca','#545f7d','#eef2f8','#fff2b8','#d3dfee'
# 每个图标: (白底形状序号, [(路径, 颜色[, 线宽])])
GEAR='M45 17h10l2 9l7 3l8-5l7 7l-5 8l3 7l9 2v10l-9 2l-3 7l5 8l-7 7l-8-5l-7 3l-2 9H45l-2-9l-7-3l-8 5l-7-7l5-8l-3-7l-9-2V48l9-2l3-7l-5-8l7-7l8 5l7-3Z'
ART={
'files':(0,[(R(18,26,34,20,6),ORG),(R(18,34,64,44,7),'#f3c26a'),(R(24,38,52,30,3),'#fbf7ee'),(R(18,48,64,30,7),YEL)]),
'browser':(1,[(C(50,50,31),BLU),('M30 36Q42 22 54 34Q52 46 40 42Q32 48 30 36Z',GRN),('M54 56Q70 48 76 60Q68 76 56 74Z',GRN)]),
'terminal':(3,[(R(19,24,62,52,9),DRK),('M31 39l11 10l-11 10',GRN,6),('M50 62h18',WHT,6)]),
'mail':(2,[(R(19,30,62,42,6),WHT),('M19 35L50 57L81 35L78 31Q77 30 74 30H26Q23 30 22 31Z',PAL),(C(67,58,8),RED)]),
'music':(0,[('M42 66V30L72 22V60',PUR,7),(C(35,67,11),PUR),(C(65,61,11),RED)]),
'photos':(3,[(R(19,26,62,48,8),BLU),(C(65,40,7),YEL),('M22 70L40 46L54 64L63 55L79 71Q77 74 73 74H28Q23 74 22 70Z',GRN)]),
'settings':(5,[(GEAR,GRY),(C(50,53,17),'#dde1e7'),(C(50,53,8),'#69707d')]),
'store':(2,[('M37 42V33Q50 15 63 33V42',ORG,6),(R(24,38,52,40,9),RED),(C(50,57,9),CRM)]),
'calendar':(4,[(R(23,24,54,56,7),WHT),(R(23,24,54,17,7),RED),(R(32,49,11,10,3),BLU),(R(48,49,11,10,3),PAL),(R(32,64,11,10,3),PAL),(R(48,64,11,10,3),PAL)]),
'notes':(4,[(R(24,18,52,64,5),CRM),(R(24,18,52,13,5),'#d49a70'),(R(32,42,36,4,2),'#c2b484'),(R(32,53,36,4,2),'#c2b484'),(R(32,64,24,4,2),'#c2b484')]),
'calculator':(4,[(R(27,16,46,68,9),GRY),(R(33,23,34,17,4),'#dff0e2'),(C(39,52,5),WHT),(C(50,52,5),WHT),(C(61,52,5),ORG),(C(39,68,5),WHT),(C(50,68,5),WHT),(C(61,68,5),ORG)]),
'camera':(3,[(R(36,24,28,14,4),'#a3a9b4'),(R(17,33,66,43,9),'#878d99'),(C(50,55,17),'#dde1e7'),(C(50,55,11),DRK),(C(46,51,3.5),'#d9e8ff'),(C(73,42,4),YEL)]),
'video':(1,[(R(20,27,60,46,11),RED),('M42 37L66 50L42 63Z',WHT)]),
'document':(4,[('M27 18H60L75 33V82H27Z',WHT),('M60 18V33H75Z',BLU),(R(36,44,30,5,2),PAL),(R(36,56,30,5,2),PAL),(R(36,68,20,5,2),PAL)]),
'help':(0,[(C(50,50,30),YEL),('M40 42q1-13 11-13q13 2 7 13q-8 5-8 13',WHT,7),(C(50,66,4.5),WHT)]),
'clock':(0,[(C(50,50,32),PAL),(C(50,50,25),WHT),('M50 33V51L62 58',DRK,6)]),
'monitor':(3,[(R(18,24,64,45,7),DRK),('M25 49h13l7-14l10 26l8-12h12',GRN,4.5),(R(40,73,20,8,3),GRY)]),
'update':(0,[(C(50,50,30),GRN),('M66 43a18 18 0 1 0 1 13',WHT,7),('M62 30L78 44L58 49Z',WHT)]),
'writer':(4,[(R(25,17,50,66,6),BLU),(R(34,31,32,5,2),WHT),(R(34,43,32,5,2),WHT),(R(34,55,21,5,2),WHT)]),
'calc':(4,[(R(21,23,58,54,7),GRN),(R(28,39,19,13,2),WHT),(R(53,39,19,13,2),WHT),(R(28,58,19,13,2),WHT),(R(53,58,19,13,2),WHT)]),
'impress':(2,[(R(20,24,60,42,6),ORG),(C(40,45,11),CRM),(R(56,38,16,5,2),WHT),(R(56,49,16,5,2),WHT),(R(46,66,8,12,2),GRY),(R(34,76,32,6,3),GRY)]),
'draw':(2,[(C(40,40,17),RED),(C(62,44,17),YEL),(C(49,62,17),BLU)]),
'network':(1,[('M24 44Q50 20 76 44',BLU,8),('M35 56Q50 42 65 56',BLU,8),(C(50,69,8),DRK)]),
'language':(2,[(R(19,24,48,38,12),PUR),(R(39,44,42,34,12),BLU),('M50 68l10-18l10 18M54 62h12',WHT,4),('M28 36h24M40 31v5M30 52q16-4 18-16',WHT,4)]),
'code':(3,[(R(18,24,64,52,9),DRK),('M31 39L42 50L31 61',GRN,6),('M50 61H68',WHT,5),(C(70,34,4),YEL)]),
'startup':(2,[(R(22,25,56,50,8),BLU),(R(29,32,42,35,5),WHT),('M45 39L61 50L45 61Z',GRN),(R(38,68,24,5,2),ORG)]),
'scan':(4,[(R(29,19,42,61,5),WHT),('M37 31H63M37 40H57M37 49H63',PAL,3),('M24 37V27Q24 23 28 23H38M76 37V27Q76 23 72 23H62M24 62V72Q24 76 28 76H38M76 62V72Q76 76 72 76H62',BLU,4)]),
'drivers':(5,[(R(27,27,46,46,10),BLU),(GEAR,YEL),('M45 50H55M50 45V55',DRK,4)]),
'power':(1,[(R(19,27,62,47,8),DRK),(R(25,34,50,33,5),'#fff2b8'),('M31 54H39L44 42L51 62L57 49L62 54H69',GRN,4),(C(50,75,4),YEL)]),
'game':(0,[(R(19,33,62,39,17),PUR),('M35 44V61M27 52H43',WHT,5),(C(62,48,4),YEL),(C(70,58,4),GRN)]),
'tools':(5,[(GEAR,GRY),(C(50,53,17),'#dde1e7'),(C(50,53,8),'#69707d'),('M61 60L75 74',ORG,6)]),
}
# (关键字, 图形名)，按顺序匹配应用 ID
MATCH=[(('nautilus','nemo'),'files'),(('firefox','chrom','epiphany','browser','edge'),'browser'),(('terminal','ptyxis','console','byobu'),'terminal'),
 (('thunderbird','evolution','geary','mail'),'mail'),(('rhythmbox','music'),'music'),(('loupe','eog','shotwell','photos','image'),'photos'),
 (('gnome.settings','control-center'),'settings'),(('startup','gnome-session-properties'),'startup'),(('simple-scan','scanner'),'scan'),
 (('additional-drivers','software-properties-drivers','driver-manager','jockey'),'drivers'),(('software-properties','update','upgrade'),'update'),(('software','snap-store','app-center'),'store'),
 (('idle','thonny','geany','vscodium','code-oss'),'code'),(('powerstats','energy-statistics','power-statistics'),'power'),
 (('calendar',),'calendar'),(('texteditor','gedit','text-editor'),'notes'),(('calculator',),'calculator'),(('snapshot','cheese','camera'),'camera'),
 (('totem','videos','vlc'),'video'),(('writer',),'writer'),(('libreoffice-calc',),'calc'),(('impress',),'impress'),(('draw','gimp','inkscape','paint'),'draw'),
 (('evince','papers','document','libreoffice'),'document'),(('yelp','help'),'help'),(('clocks',),'clock'),(('monitor','sysprof','power-statistics'),'monitor'),
 (('nm-connection','network','remmina'),'network'),(('language',),'language')]
def fallback(ident, salt=0):
    """Unknown apps get a deterministic, letter-free geometric illustration."""
    digest=hashlib.blake2b(f'{ident}\0{salt}'.encode(),digest_size=16).digest()
    palette=[RED,ORG,GRN,BLU,PUR,DRK]
    a,b,c=(palette[digest[i]%len(palette)] for i in (1,2,3))
    motifs=[
      [(C(50,50,25),a),(C(50,50,12),b),(C(50,50,4),c)],
      [(R(27,28,46,44,8),a),(R(36,37,28,26,5),WHT),(R(42,43,16,14,3),b)],
      [('M50 22L77 70H23Z',a),(C(50,56,8),b),(R(46,65,8,5,2),c)],
      [(R(26,30,48,12,5),a),(R(31,46,38,12,5),b),(R(36,62,28,10,5),c)],
      [(C(37,40,13),a),(C(63,40,13),b),(C(50,63,13),c)],
      [('M25 58Q36 34 50 52T75 46',a,7),('M25 68Q36 44 50 62T75 56',b,5),(C(50,37,7),c)],
      [('M50 22L58 42L79 43L63 57L68 78L50 67L32 78L37 57L21 43L42 42Z',a),(C(50,51,8),b)],
      [(R(28,29,44,42,10),a),('M50 36V64M36 50H64',WHT,6),(C(50,50,5),b)],
      [('M29 35H71V65H29Z',a),('M39 44L50 55L61 44',WHT,5),(C(50,63,5),b)],
      [('M28 61L40 39L52 58L61 45L73 64Z',a),(C(39,34,5),b),(C(65,35,5),c)],
      [(R(29,28,42,44,9),a),(C(42,43,7),WHT),(C(58,43,7),WHT),('M39 59Q50 68 61 59',b,4)],
      [('M31 34L50 24L69 34V59L50 73L31 59Z',a),('M31 34L50 46L69 34M50 46V72',WHT,4),(C(50,48,6),b)],
    ]
    return digest[0]%len(SHAPES),motifs[digest[4]%len(motifs)]

def variant(art,ident,salt=0):
    digest=hashlib.blake2b(f'{ident}\0variant\0{salt}'.encode(),digest_size=8).digest()
    shape=(art[0]+digest[0])%len(SHAPES)
    parts=[tuple(part) for part in art[1]]
    palette=[RED,ORG,GRN,BLU,PUR,DRK]
    choices=[i for i,part in enumerate(parts) if part[1] not in (WHT,'#fff','#ffffff')]
    if choices:
        index=choices[digest[1]%len(choices)]
        part=parts[index]
        color=palette[digest[2]%len(palette)]
        parts[index]=(part[0],color,*part[2:])
    return shape,parts

def match(ident, salt=0, categories=''):
    low=ident.lower()
    art=next((ART[a] for keys,a in MATCH if any(k in low for k in keys)), None)
    if art is None:
        cats=set(categories.split(';'))
        art=(ART['code'] if 'Development' in cats else ART['video'] if 'AudioVideo' in cats else
             ART['document'] if 'Office' in cats else ART['photos'] if 'Graphics' in cats else
             ART['network'] if 'Network' in cats else ART['game'] if 'Game' in cats else
             ART['tools'] if 'Utility' in cats or 'System' in cats else None)
    if art is None:
        return fallback(ident,salt)
    return art if salt==0 else variant(art,ident,salt)
def _mix(c,t,a):
    x=[int(c[i:i+2],16) for i in (1,3,5)]; y=[int(t[i:i+2],16) for i in (1,3,5)]
    return '#%02x%02x%02x'%tuple(round(p+(q-p)*a) for p,q in zip(x,y))
def tile(art):
    shape,parts=art
    box='filterUnits="userSpaceOnUse" x="0" y="0" width="100" height="100"'
    defs=(f'<filter id="sh" {box}><feDropShadow dx="0" dy="1.6" stdDeviation="1.6" flood-opacity=".22"/></filter>'
      f'<filter id="clay" {box}><feGaussianBlur in="SourceAlpha" stdDeviation="2.6" result="b"/>'
      '<feSpecularLighting in="b" surfaceScale="5" specularConstant=".95" specularExponent="14" lighting-color="#fff" result="s"><feDistantLight azimuth="235" elevation="42"/></feSpecularLighting>'
      '<feComposite in="s" in2="SourceAlpha" operator="in" result="s2"/><feComposite in="SourceGraphic" in2="s2" operator="arithmetic" k2="1" k3="1" result="l"/>'
      '<feDropShadow in="l" dx="1" dy="2.6" stdDeviation="2.2" flood-opacity=".28"/></filter>')
    body=''
    for part in parts:
        p,c=part[0],_mix(part[1],'#ffffff',.06)
        if len(part)>2:
            body+=f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{part[2]}" stroke-linecap="round" stroke-linejoin="round" filter="url(#clay)"/>'
        else:
            body+=f'<path d="{p}" fill="{c}" stroke="{c}" stroke-width="2" stroke-linejoin="round" filter="url(#clay)"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 100 100"><defs>{defs}</defs>'
      f'<path d="{SHAPES[shape]}" fill="#ffffff" filter="url(#sh)"/><g transform="translate(50 50) scale(.93) translate(-50 -51)">{body}</g></svg>')
