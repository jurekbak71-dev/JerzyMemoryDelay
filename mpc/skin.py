import sys,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'tools'))
import gen_ui as g
out=root/'build'/'Jerzy Audio - VST - Jerzy Memory Delay'/'Plugin Skins'
def get(o,k):return next(v for a,v in o if a==k)
def put(o,k,v):
 for i,(a,b) in enumerate(o):
  if a==k:o[i]=(k,v);return
 o.append((k,v))
t=json.loads((out/'TUI.json').read_text(),object_pairs_hook=g.Obj)
pd=get(t,'pageData');tab=get(pd,'tabs')[0];d=get(tab,'componentDefinition')
defs=get(get(pd,'componentDefinitions'),'localComponentDefinitions')
def add(name,c):defs.append(g.obj(('key',name),('value',c)))
S=.785;X=216
def rect(x,y,w,h):return f'{X+round(x*S)} {round(y*S)} {round(w*S)} {round(h*S)}'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def txt(dr,xy,s,n,col,anchor='mm'):dr.text(xy,s,font=ImageFont.truetype(font,n),fill=col,anchor=anchor)
panel=Image.new('RGB',(1080,800),(20,32,34));dr=ImageDraw.Draw(panel)
for i,col in enumerate([(55,58,56),(127,130,123),(243,240,222),(217,218,204),(236,233,215)]):
 dr.rounded_rectangle((25+i*3,15+i*3,1055-i*3,779-i*6),38-i*2,fill=col)
dr.polygon([(45,115),(70,82),(1025,463),(1034,490),(1034,720),(1017,738),(63,738),(45,720)],fill=(19,21,23))
for x in (65,1015):
 for y in (51,710):
  dr.ellipse((x-7,y-7,x+7,y+7),fill=(160,160,154));dr.line((x-3,y+2,x+3,y-2),fill=(70,70,65),width=2)
cream=(232,229,212);red=(211,42,37)
for xy,s,n,col in [((100,55),'JERZY AUDIO',20,(39,42,40)),((82,340),'DELUXE',32,red),((76,410),'MEMORY',80,cream),((78,495),'DELAY',80,cream),((342,334),'OVERLOAD',11,cream),((75,565),'CIRCUIT',12,cream),((77,610),'CIRCUIT DETAILS',12,cream),((755,670),'JERZY AUDIO',23,cream),((729,701),'BUCKET BRIGADE / MPC',11,cream)]:
 txt(dr,xy,s,n,col,'lm')
txt(dr,(995,58),'ANALOG MEMORY COLLECTION',11,(88,91,83),'rm')
txt(dr,(1000,449),'Echo / Chorus / Vibrato',19,red,'rm')
txt(dr,(705,647),'EFFECT',11,cream)
for i,s in enumerate(('BLEND','LEVEL','FEEDBACK','CHORUS / VIBRATO','DEPTH','DELAY')):
 txt(dr,(145+i*156,270),s,13,cream if i<3 else (48,51,47))
 dr.rectangle((80+i*156,284,210+i*156,306),fill=(21,23,25))
# Details occupy original drawer permanently; no fake drawer button.
dr.rectangle((77,634,617,719),fill=(37,42,43))
for x,s in [(130,'BOOST'),(235,'SQUELCH'),(365,'LFO SHAPE'),(520,'MODULATION')]:txt(dr,(x,650),s,12,cream)
bg=Image.new('RGB',(1280,628),(13,19,21));bg.paste(panel.resize((848,628),Image.Resampling.LANCZOS),(X,0));dr=ImageDraw.Draw(bg)
for x,title in [(35,'INPUT'),(1100,'OUTPUT')]:
 txt(dr,(x+62,93),title,18,cream)
 for i,s in enumerate(('LP','LR','RP','RR')):txt(dr,(x+12+i*30,490),s,11,cream)
 txt(dr,(x+58,520),'-60..+6 dBFS',12,cream)
bg.save(out/'memory-panel.png')
def strip(name,size,disabled=False):
 im=Image.new('RGBA',(size,size*101))
 for i in range(101):
  f=Image.new('RGBA',(size,size));dr=ImageDraw.Draw(f);c=size/2;r=size*.365
  for j in range(11):
   a=math.radians(135+j*27);dr.line((c+math.cos(a)*(r+5),c+math.sin(a)*(r+5),c+math.cos(a)*(r+10),c+math.sin(a)*(r+10)),fill=(135,132,120),width=1)
  dr.ellipse((c-r+3,c-r+6,c+r+3,c+r+6),fill=(0,0,0,100))
  dr.ellipse((c-r,c-r,c+r,c+r),fill=(25,26,26),outline=(125,124,114),width=2)
  for j in range(64):
   a=j*math.tau/64;dr.line((c+math.cos(a)*(r-3),c+math.sin(a)*(r-3),c+math.cos(a)*(r-1),c+math.sin(a)*(r-1)),fill=(87,85,77) if j%2 else (6,7,8))
  a=math.radians(135+270*i/100);dr.line((c+math.cos(a)*r*.5,c+math.sin(a)*r*.5,c+math.cos(a)*r*.86,c+math.sin(a)*r*.86),fill=(110,108,101) if disabled else (247,239,217),width=3)
  im.paste(f,(0,i*size))
 im.save(out/name)
strip('knob.png',118);strip('small.png',41)
def image(name,path,bounds,param=0,frames=1,cond=None):
 data=g.obj(('version',2),('imageType','FilmStrip' if frames>1 else 'Regular'),('colour','0'),('image',path),('handleName','Parameter '+str(param)))
 if frames>1:data.append(('numFrames',frames))
 return g.entry(name,'Image',data,bounds,'No','Hide' if cond else 'Show','Always',remap=[('Data','Parameter '+str(param))],invalidating=[cond] if cond else None)
def ctrl(name,kind,bounds,p,cond=None):
 return g.entry(name,kind,g.obj(('version',1),('handleName','Data')),bounds,'Yes','Hide','Always',remap=[('Data','Parameter '+str(p))],invalidating=[cond] if cond else None)
def value(name,bounds,p,cond=None):
 return g.entry(name,'Label',g.label_data('Value','ffe8e5d4',12,'horizontallyCentred verticallyCentred'),bounds,'No','Hide' if cond else 'Show','Always',remap=[('Data','Parameter '+str(p))],invalidating=[cond] if cond else None)
def knob(name,img,size):
 add(name,g.component_definition(g.control_actions('knob overlay'),[g.entry('knob','Knob',g.knob_filmstrip_data(img,101),f'0 0 {size} {size}','No','Show','Always')],'00000000'))
knob('memoryKnob','knob.png',118);knob('smallKnob','small.png',41)
children=[]
for i in range(6):
 x=70+i*156
 if i in (3,4):
  for m in range(6):
   cond=f'IndexedEnabling/{m}/6/Parameter 6'
   children.append(ctrl(f'Dial {i}-{m}','memoryKnob',rect(x,105,150,150),i,cond) if m>=3 else image(f'Inactive {i}-{m}','knob.png',rect(x,105,150,150),i,101,cond))
 elif i==5:
  children.append(ctrl('Delay','memoryKnob',rect(x,105,150,150),i,'IndexedEnabling/0/2/Parameter 12'))
  children.append(image('Synced Delay','knob.png',rect(x,105,150,150),i,101,'IndexedEnabling/1/2/Parameter 12'))
 else:children.append(ctrl('Dial '+str(i),'memoryKnob',rect(x,105,150,150),i))
 if i==5:
  children.append(value('Free delay',rect(x+10,284,130,22),5,'IndexedEnabling/0/2/Parameter 12'))
  children.append(value('Synced division',rect(x+10,284,130,22),13,'IndexedEnabling/1/2/Parameter 12'))
 else:children.append(value('Value '+str(i),rect(x+10,284,130,22),i))
def menu(name,w,h):
 add(name,g.component_definition(g.control_actions('menu overlay'),[g.entry('value','Label',g.label_data('Value','ffe8e5d4',13,'horizontallyCentred verticallyCentred'),f'0 0 {w} {h}','No','Show','Always')],'ff252a2b'))
menu('circuitMenu',212,25);menu('divisionMenu',122,24);menu('waveMenu',98,22)
children.append(ctrl('Circuit','circuitMenu',rect(159,550,270,32),6))
children.append(ctrl('Division','divisionMenu',rect(460,593,155,30),13,'IndexedEnabling/1/2/Parameter 12'))
def button(name,label,w,h,foot=False):
 for on in (0,1):
  im=Image.new('RGBA',(w,h));dr=ImageDraw.Draw(im)
  if foot:
   r=w*.4;cx=w/2;cy=h/2
   dr.polygon([(cx+r*math.cos(math.radians(30+j*60)),cy+r*math.sin(math.radians(30+j*60))) for j in range(6)],fill=(174,174,164),outline=(225,222,208))
   dr.ellipse((cx-r*.75,cy-r*.75,cx+r*.75,cy+r*.75),fill=(90,91,87))
   dr.ellipse((cx-r*.52,cy-r*.52,cx+r*.52,cy+r*.52),fill=(154,156,149) if on else (213,216,204))
  else:
   dr.rounded_rectangle((0,0,w-1,h-1),4,fill=(139,48,37) if on else (42,47,48),outline=(168,173,155))
   txt(dr,(w//2,h//2),label,10,cream)
  im.save(out/f'{name}-{on}.png')
 add(name,g.component_definition(g.control_actions('menu overlay',False),[g.entry('switch','Button',g.button_data(name+'-1.png',name+'-0.png',1,1),f'0 0 {w} {h}','No','Show','Always')],'00000000'))
button('sync','TEMPO SYNC',122,25);button('foot','',88,88,True);button('boost','BOOST',63,22);button('mod','MOD ON',86,22)
children.extend([ctrl('Tempo Sync','sync',rect(460,550,155,32),12),ctrl('Bypass','foot',rect(650,525,112,112),8),ctrl('Boost','boost',rect(92,667,80,28),9,'IndexedEnabling/0/6/Parameter 6')])
for m in (1,2):children.append(ctrl('Squelch '+str(m),'smallKnob',rect(209,659,52,52),10,f'IndexedEnabling/{m}/6/Parameter 6'))
for m in (3,4,5):
 cond=f'IndexedEnabling/{m}/6/Parameter 6'
 children.extend([ctrl('Wave '+str(m),'waveMenu',rect(302,668,125,28),7,cond),ctrl('Mod '+str(m),'mod',rect(467,668,110,28),11,cond)])
for name,cols,p,x,y in [('active',[(255,133,32),(72,30,22)],8,690,494),('overload',[(72,30,22),(243,45,25)],14,300,320)]:
 im=Image.new('RGBA',(24,48));dr=ImageDraw.Draw(im)
 for i,col in enumerate(cols):
  dr.ellipse((4,4+24*i,20,20+24*i),fill=(17,17,17));dr.ellipse((6,6+24*i,18,18+24*i),fill=col)
 im.save(out/(name+'.png'));children.append(image(name,name+'.png',rect(x,y,30,30),p,2))
meter=Image.new('RGBA',(20,360*61))
for i in range(61):
 f=Image.new('RGBA',(20,360),(38,40,41));dr=ImageDraw.Draw(f)
 for j in range(i):
  y=359-j*6;dr.rectangle((1,y-4,18,y),fill=(80,190,115) if j<48 else ((230,180,60) if j<55 else (220,64,58)))
 meter.paste(f,(0,i*360))
meter.save(out/'meter.png')
for i in range(8):children.append(image('Meter '+str(i),'meter.png',f'{(35 if i<4 else 1100)+(i%4)*30} 120 20 360',15+i,61))
put(d,'componentsData',children);put(d,'backgroundData',g.background_data('ff10191b','memory-panel.png'))
# Existing Q-Link map remains intact; omit misleading fixed focus boxes on this layout.
put(tab,'qlinkBoundsData',[])
(out/'TUI.json').write_text(g.dump_json(t)+'\n')
for name in g.referenced_images(t,set()):assert (out/name).is_file(),name
assert g.dump_json(json.loads((out/'TUI.json').read_text(),object_pairs_hook=g.Obj))==g.dump_json(t)
print('Memory skin generated, assets present, ordered JSON roundtrip PASS')
