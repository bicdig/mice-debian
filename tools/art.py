"""Mice 手绘图标：柔和颜色、深色蜡笔描边，每个应用一个不同的具体物件。"""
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
'help':(0,[(C(50,50,31),RED),(C(50,50,14),WHT),(R(45,19,10,18,2),WHT),(R(45,63,10,18,2),WHT),(R(19,45,18,10,2),WHT),(R(63,45,18,10,2),WHT)]),
'clock':(0,[(C(50,50,32),PAL),(C(50,50,25),WHT),('M50 33V51L62 58',DRK,6)]),
'monitor':(3,[(R(18,24,64,45,7),DRK),('M25 49h13l7-14l10 26l8-12h12',GRN,4.5),(R(40,73,20,8,3),GRY)]),
'update':(0,[(C(50,50,30),GRN),('M66 43a18 18 0 1 0 1 13',WHT,7),('M62 30L78 44L58 49Z',WHT)]),
'writer':(4,[(R(25,17,50,66,6),BLU),(R(34,31,32,5,2),WHT),(R(34,43,32,5,2),WHT),(R(34,55,21,5,2),WHT)]),
'calc':(4,[(R(21,23,58,54,7),GRN),(R(28,39,19,13,2),WHT),(R(53,39,19,13,2),WHT),(R(28,58,19,13,2),WHT),(R(53,58,19,13,2),WHT)]),
'impress':(2,[(R(20,24,60,42,6),ORG),(C(40,45,11),CRM),(R(56,38,16,5,2),WHT),(R(56,49,16,5,2),WHT),(R(46,66,8,12,2),GRY),(R(34,76,32,6,3),GRY)]),
'draw':(2,[(C(40,40,17),RED),(C(62,44,17),YEL),(C(49,62,17),BLU)]),
'network':(1,[('M24 44Q50 20 76 44',BLU,8),('M35 56Q50 42 65 56',BLU,8),(C(50,69,8),DRK)]),
'language':(2,[(R(19,24,48,38,12),PUR),(R(39,44,42,34,12),BLU),(C(50,61,4),WHT),(C(60,61,4),WHT),(C(70,61,4),WHT)]),
}
# 物件库：{c} 会换成每个应用自己的颜色
def _o(*parts): return list(parts)
OBJECTS={
'leaf':_o(('M22 74Q16 28 78 22Q82 70 34 72Z','{c}'),('M24 76L60 40',WHT,4)),
'star':_o(('M50 18L59 40L83 42L65 57L71 80L50 67L29 80L35 57L17 42L41 40Z','{c}')),
'heart':_o(('M50 78C10 52 18 22 36 24Q46 25 50 36Q54 25 64 24C82 22 90 52 50 78Z','{c}')),
'rocket':_o(('M50 16Q70 34 62 66H38Q30 34 50 16Z',WHT),('M38 52L24 72L40 68ZM62 52L76 72L60 68Z','{c}'),(C(50,42,8),'{c}'),('M43 68L50 84L57 68Z',ORG)),
'key':_o((C(34,50,17),'{c}'),(C(34,50,6),WHT),(R(48,45,36,10,4),'{c}'),(R(68,52,7,14,2),'{c}'),(R(79,52,6,10,2),'{c}')),
'lock':_o(('M34 48V36Q34 20 50 20T66 36V48',GRY,8),(R(24,44,52,38,9),'{c}'),(C(50,60,6),WHT),(R(47,62,6,12,2),WHT)),
'bulb':_o(('M50 18Q76 20 74 44Q72 54 62 62V66H38V62Q28 54 26 44Q24 20 50 18Z','{c}'),(R(39,68,22,14,4),GRY)),
'umbrella':_o(('M16 50Q22 18 50 18T84 50Q72 42 62 50Q50 42 38 50Q28 42 16 50Z','{c}'),('M50 50V72Q50 82 40 78',DRK,6)),
'cup':_o(('M70 42Q88 42 84 56Q80 66 68 62',GRY,7),('M24 34H72V62Q70 80 48 80T24 62Z','{c}'),('M38 26V18M54 26V16',GRY,5)),
'book':_o(('M18 24Q34 18 49 28V80Q34 70 18 74Z','{c}'),('M82 24Q66 18 51 28V80Q66 70 82 74Z','{c}'),('M28 38H40M60 38H72M28 50H40M60 50H72',WHT,4)),
'flag':_o((R(24,16,7,68,3),GRY),('M31 20Q48 14 58 24T80 24V52Q68 60 56 50T31 52Z','{c}')),
'anchor':_o((C(50,25,8),'{c}'),('M50 33V78M34 44H66M22 56Q26 78 50 78T78 56','{c}',8)),
'kite':_o(('M52 16L78 42L48 66L26 40Z','{c}'),('M52 16L48 66M26 40L78 42',WHT,3),('M48 66Q40 74 50 78T40 86',DRK,4)),
'balloon':_o(('M50 16Q74 18 74 42Q70 64 50 66Q30 64 26 42Q26 18 50 16Z','{c}'),('M45 66H55L50 72Z','{c}'),('M50 72Q42 78 52 86',DRK,3)),
'gift':_o((R(22,44,56,38,5),'{c}'),(R(18,32,64,16,4),'{c}'),(R(44,32,12,50,1),CRM),('M50 32Q28 14 34 30ZM50 32Q72 14 66 30Z',CRM)),
'bell':_o(('M50 18Q70 20 70 46Q70 62 80 70H20Q30 62 30 46Q30 20 50 18Z','{c}'),(C(50,77,8),ORG)),
'magnet':_o(('M28 24V52Q28 76 50 76T72 52V24','{c}',17),(R(19,18,18,13,2),WHT),(R(63,18,18,13,2),WHT)),
'compass':_o((C(50,50,32),'{c}'),(C(50,50,24),WHT),('M63 37L55 55L37 63L45 45Z',RED)),
'tree':_o((R(44,58,12,26,3),'#b98a62'),('M50 14L70 42H60L78 68H22L40 42H30Z','{c}')),
'mushroom':_o((R(39,50,22,32,9),CRM),('M16 56Q18 18 50 18T84 56Q68 62 50 58T16 56Z','{c}'),(C(36,40,6),WHT),(C(60,34,7),WHT)),
'house':_o((R(26,44,48,38,4),CRM),('M16 50L50 18L84 50Z','{c}'),(R(43,60,14,22,3),'{c}')),
'moon':_o(('M58 18Q30 22 28 50Q30 80 62 82Q74 80 80 72Q48 74 46 48Q46 28 58 18Z','{c}')),
'cloud':_o(('M28 72Q12 70 16 56Q18 46 30 46Q32 26 52 28Q66 30 70 44Q86 44 84 58Q84 72 70 72Z','{c}')),
'sun':_o((C(50,50,18),'{c}'),('M50 16V24M50 76V84M16 50H24M76 50H84M26 26L32 32M68 68L74 74M74 26L68 32M32 68L26 74','{c}',6)),
'drop':_o(('M50 16Q76 46 74 60Q72 82 50 82T26 60Q24 46 50 16Z','{c}'),('M37 60Q37 70 46 72',WHT,4)),
'gem':_o(('M32 24H68L84 42L50 82L16 42Z','{c}'),('M16 42H84M38 42L50 82L62 42L54 24M46 24L38 42',WHT,2.5)),
'puzzle':_o(('M24 36H40Q36 18 50 18T60 36H76V52Q92 48 92 61T76 70V82H24V66Q40 70 40 58T24 52Z','{c}')),
'plane':_o(('M14 46L84 18L66 80L48 60Z',WHT),('M48 60L84 18L40 54L42 78Z','{c}')),
'boat':_o(('M48 16V58H20Z',WHT),('M54 24L78 58H54Z','{c}'),('M16 64H84L70 80H30Z','{c}')),
'apple':_o(('M50 34Q74 24 78 48Q78 78 60 80L50 77L40 80Q22 78 22 48Q26 24 50 34Z','{c}'),('M50 32Q50 22 58 16',DRK,4),('M52 26Q62 16 72 22Q64 32 52 26Z',GRN)),
'fish':_o(('M18 50Q34 24 60 34L82 24Q76 50 82 76L60 66Q34 76 18 50Z','{c}'),(C(34,45,4.5),WHT)),
'crown':_o(('M18 72L20 30L36 48L50 22L64 48L80 30L82 72Z','{c}'),(R(20,74,60,9,3),ORG)),
'glasses':_o((C(30,54,17),'{c}'),(C(70,54,17),'{c}'),(C(30,54,9),WHT),(C(70,54,9),WHT),('M43 50Q50 44 57 50',DRK,4)),
'hourglass':_o(('M30 24H70Q68 42 54 50Q68 58 70 76H30Q32 58 46 50Q32 42 30 24Z',WHT),('M38 34H62L50 46ZM36 74Q50 54 64 74Z','{c}'),(R(24,15,52,10,4),'{c}'),(R(24,75,52,10,4),'{c}')),
'plug':_o((R(36,18,8,20,3),GRY),(R(56,18,8,20,3),GRY),('M26 36H74V48Q72 66 50 68T26 48Z','{c}'),('M50 68V84',DRK,7)),
'wrench':_o(('M32 16Q18 22 20 36Q24 48 40 46L68 76Q76 84 82 76Q86 70 80 66L52 38Q56 22 42 16V30H32Z','{c}')),
'hammer':_o(('M36 40L76 80',ORG,10),('M18 36L42 14Q58 14 64 30L54 30L36 50Z','{c}')),
'magnifier':_o(('M60 60L80 80',DRK,11),(C(42,42,25),'{c}'),(C(42,42,16),WHT)),
'brush':_o(('M80 18L52 52',ORG,10),('M46 48L58 60Q50 82 18 82Q30 72 28 62Q32 48 46 48Z','{c}')),
'scissors':_o(('M30 22L62 66M70 22L38 66',GRY,8),(C(31,73,10),'{c}'),(C(69,73,10),'{c}'),(C(31,73,4),WHT),(C(69,73,4),WHT)),
'pin':_o(('M50 84Q22 54 24 40Q28 18 50 18T76 40Q78 54 50 84Z','{c}'),(C(50,41,10),WHT)),
'box':_o(('M18 36L50 22L82 36L50 50Z',CRM),('M18 36L50 50V82L18 68Z','{c}'),('M82 36L50 50V82L82 68Z','{c}')),
'trophy':_o(('M30 28Q12 28 20 42Q26 50 36 48M70 28Q88 28 80 42Q74 50 64 48','{c}',6),('M30 18H70V40Q68 60 50 60T30 40Z','{c}'),(R(45,58,10,16,2),'{c}'),(R(30,72,40,11,3),DRK)),
'gamepad':_o(('M30 32H70Q86 34 86 62Q84 78 72 72L62 62H38L28 72Q16 78 14 62Q14 34 30 32Z','{c}'),('M28 46H42M35 39V53',WHT,5),(C(63,43,4.5),WHT),(C(72,52,4.5),WHT)),
'headphones':_o(('M24 60V48Q24 20 50 20T76 48V60',DRK,7),(R(16,50,18,30,8),'{c}'),(R(66,50,18,30,8),'{c}')),
'printer':_o((R(30,16,40,24,3),WHT),(R(18,36,64,32,7),'{c}'),(R(30,56,40,28,3),WHT),('M38 66H62M38 75H54',GRY,4)),
'drive':_o((R(20,28,60,46,9),'{c}'),(C(46,49,15),WHT),(C(46,49,4),GRY),(C(69,65,4),GRN)),
'robot':_o(('M50 30V18',DRK,5),(C(50,17,5),RED),(R(24,30,52,46,12),'{c}'),(C(38,50,7),WHT),(C(62,50,7),WHT),(R(38,63,24,6,3),WHT)),
}
COLORS=[RED,ORG,YEL,GRN,BLU,PUR]
# (关键字, 图形名)，按顺序匹配应用 ID。ART 里的图形和 OBJECTS 里的物件都可以用
MATCH=[(('nemo',),'files'),(('nautilus',),'box'),(('firefox',),'browser'),(('chrom','epiphany','browser','edge'),'compass'),(('terminal','ptyxis','console'),'terminal'),
 (('thunderbird','evolution','geary','mail'),'mail'),(('rhythmbox','music'),'music'),(('loupe','eog','shotwell','photos','image-viewer'),'photos'),
 (('gnome.settings','control-center'),'settings'),(('update','upgrade'),'update'),(('software-properties',),'wrench'),(('software','snap-store','app-center'),'store'),
 (('calendar',),'calendar'),(('texteditor','gedit','text-editor'),'notes'),(('calculator',),'calculator'),(('snapshot','cheese','camera'),'camera'),
 (('totem','videos','vlc'),'video'),(('writer',),'writer'),(('libreoffice-calc',),'calc'),(('impress',),'impress'),(('draw','gimp','inkscape','paint'),'draw'),
 (('libreoffice-math',),'puzzle'),(('evince','papers'),'document'),(('libreoffice',),'book'),(('yelp','help'),'help'),(('clocks',),'clock'),(('monitor','sysprof'),'monitor'),(('power',),'plug'),
 (('nm-connection','network'),'network'),(('remmina',),'plane'),(('language',),'language'),(('disk',),'drive'),(('roller','archive'),'gift'),(('print','printer'),'printer'),
 (('seahorse','password','keyring'),'key'),(('firewall','security'),'lock'),(('startup',),'rocket'),(('font',),'brush'),(('character','emoji'),'star'),
 (('game','steam','aisleriot','mahjongg','mines','sudoku'),'gamepad'),(('logs','baobab','analyzer'),'magnifier'),(('weather',),'cloud'),(('maps',),'pin'),
 (('transmission','torrent'),'magnet'),(('screenshot',),'scissors'),(('audio','sound'),'headphones'),(('session','tweak'),'hammer')]
def assign(idents):
    """给每个应用分配图标，尽量一个物件只用一次。返回 {应用ID: (白底形状, 图形)}。"""
    used, out = set(), {}
    ordered=sorted(idents, key=lambda i:(0 if 'nemo' in i else 1, i))
    for ident in ordered:                      # 先分配有明确含义的
        low=ident.lower()
        key=next((a for keys,a in MATCH if any(k in low for k in keys)), None)
        if key and key not in used:
            used.add(key)
            n=sum(map(ord,ident))
            out[ident]=ART[key] if key in ART else (n%6,[tuple(COLORS[n%6] if v=='{c}' else v for v in p) for p in OBJECTS[key]])
    names=list(OBJECTS)
    combos=set()
    for ident in ordered:                      # 其余的从物件库里挑没用过的
        if ident in out: continue
        n=sum(map(ord,ident))
        order=names[n%len(names):]+names[:n%len(names)]
        key=next((k for k in order if k not in used), None)
        color=COLORS[n%6]
        if key is None:                        # 物件用完后，换颜色组合
            key,color=next(((k,COLORS[(n+j)%6]) for j in range(6) for k in order if (k,COLORS[(n+j)%6]) not in combos), (order[0],color))
        used.add(key); combos.add((key,color))
        out[ident]=(n%6,[tuple(color if v=='{c}' else v for v in p) for p in OBJECTS[key]])
    return out
def _mix(c,t,a):
    x=[int(c[i:i+2],16) for i in (1,3,5)]; y=[int(t[i:i+2],16) for i in (1,3,5)]
    return '#%02x%02x%02x'%tuple(round(p+(q-p)*a) for p,q in zip(x,y))
INK='#4f4a55'
def _soft(c):
    r,g,b=[int(c[i:i+2],16) for i in (1,3,5)]; y=round(.3*r+.59*g+.11*b)
    return _mix(_mix(c,'#%02x%02x%02x'%(y,y,y),.3),'#ffffff',.12)
def tile(art):
    shape,parts=art; body=''
    for part in parts:
        p,c=part[0],_soft(part[1])
        if len(part)>2:
            body+=(f'<path d="{p}" fill="none" stroke="{INK}" stroke-width="{part[2]+3}" stroke-linecap="round" stroke-linejoin="round"/>'
                   f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{max(part[2]-.5,2)}" stroke-linecap="round" stroke-linejoin="round"/>')
        else: body+=f'<path d="{p}" fill="{c}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
    crayon=('<filter id="c" filterUnits="userSpaceOnUse" x="-5" y="-5" width="110" height="110"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="2" result="n"/>'
      '<feDisplacementMap in="SourceGraphic" in2="n" scale="2.6" xChannelSelector="R" yChannelSelector="G" result="d"/><feTurbulence type="fractalNoise" baseFrequency=".75" result="g"/>'
      '<feColorMatrix in="g" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2 2.2" result="m"/><feComposite in="d" in2="m" operator="in"/></filter>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 100 100"><defs>{crayon}</defs><g filter="url(#c)">'
      f'<path d="{SHAPES[shape]}" fill="#fffdf9" stroke="#b9b2ad" stroke-width="1.3"/><g transform="translate(50 50) scale(.93) translate(-50 -51)">{body}</g></g></svg>')
