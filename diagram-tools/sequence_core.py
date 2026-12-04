from pathlib import Path
import math,html,json,xml.etree.ElementTree as ET
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT=Path(__file__).resolve().parent.parent/'docs'/'so-do'
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBold','C:/Windows/Fonts/arialbd.ttf'))
W,H=2440,1620

class Sequence:
 def __init__(self,id,title,entities):
  self.id,self.title=id,title
  self.roles=[('Nhân viên chạy bàn','actor',''),(':TableManagementView','boundary',''),(':TableService','control','')]+entities
  self.xs=[130,490,880]+[1230+i*350 for i in range(len(entities))]
  self.items=[]
 def msg(self,a,b,y,label,reply=False):self.items.append(('msg',(a,b,y,label,reply)))
 def alt(self,y,split,bottom,good,bad):self.items.append(('alt',(y,split,bottom,good,bad)))
 def note(self,x,y,w,h,text):self.items.append(('note',(x,y,w,h,text)))
 def activation(self,i,start,end):self.items.append(('activation',(i,start,end)))

def common(id,title,entities,entry,check,good,bad):
 s=Sequence(id,title,entities)
 s.msg(0,1,320,'Chọn bàn và xác nhận thao tác')
 s.msg(1,2,410,entry)
 s.msg(2,3,500,check)
 s.msg(3,2,570,'Kết quả kiểm tra bàn',True)
 s.alt(625,1260,1510,good,bad)
 s.activation(1,320,1490);s.activation(2,410,1455);s.activation(3,500,595)
 return s

s=common('05-sequence-mo-ban','Mở phiên phục vụ',
 [(':DiningTable','entity','bàn được chọn'),(':TableSession','entity','phiên mới'),(':SessionTable','entity','liên kết mới')],
 'openSession(table, by)','isAvailable()',
 '[Bàn trống và thông tin hợp lệ]','[Bàn bận hoặc thông tin không hợp lệ]')
s.msg(2,4,725,'Khởi tạo phiên: opened_by, opened_at, status = ACTIVE')
s.msg(4,2,790,'session mới',True)
s.msg(2,5,875,'Khởi tạo liên kết: session, table, linked_at')
s.msg(5,2,940,'Liên kết đã tạo',True)
s.msg(2,3,1025,'changeStatus(IN_SERVICE)')
s.msg(2,1,1125,'Trả TableSession và sơ đồ bàn mới',True)
s.msg(1,0,1195,'Hiển thị bàn đang phục vụ',True)
s.msg(2,1,1365,'Từ chối mở phiên; trả lý do',True)
s.msg(1,0,1450,'Hiển thị lý do và yêu cầu chọn lại',True)
s.activation(4,725,810);s.activation(5,875,960);s.activation(3,1025,1070)
s.note(1100,1080,1190,75,'TableSession và SessionTable chỉ được lưu khi toàn bộ thao tác thành công.')
seqs=[s]

# Separate source and destination instances even when they share the same class.
s=Sequence('06-sequence-chuyen-ban','Chuyển bàn',[
 (':DiningTable','entity','bàn nguồn'),(':DiningTable','entity','bàn đích'),
 (':SessionTable','entity','liên kết bàn nguồn'),(':TableSession','entity','phiên đang phục vụ')])
s.msg(0,1,320,'Chọn bàn nguồn và bàn đích')
s.msg(1,2,410,'transferTable(link, to)')
s.msg(2,4,490,'isAvailable()');s.msg(4,2,550,'Bàn đích còn trống?',True)
s.msg(2,6,610,'isOpen()');s.msg(6,2,665,'Phiên còn ACTIVE?',True)
s.alt(710,1260,1510,'[Đích trống; phiên được phép chuyển]','[Đích bận hoặc phiên không được phép chuyển]')
s.msg(2,5,810,'release(at)')
s.msg(2,5,895,'Tạo liên kết mới: cùng session, table = to')
s.msg(2,3,975,'changeStatus(CLEANING)')
s.msg(2,4,1055,'changeStatus(IN_SERVICE)')
s.msg(2,1,1165,'Trả kết quả chuyển bàn',True)
s.msg(1,0,1230,'Hiển thị vị trí phục vụ mới',True)
s.msg(2,1,1365,'Từ chối chuyển; giữ nguyên dữ liệu',True)
s.msg(1,0,1450,'Hiển thị lý do để chọn lại bàn',True)
s.note(1390,1120,990,80,'Giữ cùng TableSession. CustomerOrder vẫn gắn phiên cũ, không tạo lại order khi chuyển vị trí.')
for i,a,b in [(1,320,1490),(2,410,1470),(4,490,575),(6,610,685),(5,810,940),(3,975,1020),(4,1055,1100)]:s.activation(i,a,b)
seqs.append(s)

s=Sequence('07-sequence-gop-ban','Gộp hai phiên bàn',[
 (':DiningTable','entity','bàn nguồn'),(':DiningTable','entity','bàn đích'),
 (':TableSession','entity','phiên nguồn'),(':TableSession','entity','phiên đích'),
 (':SessionTable','entity','liên kết bàn nguồn'),(':CustomerOrder','entity','order phiên nguồn')])
s.msg(0,1,320,'Chọn nguồn và phiên đích giữ lại')
s.msg(1,2,410,'mergeTables(sessionDich, tableNguon)')
s.msg(2,5,490,'isOpen()');s.msg(5,2,545,'Phiên nguồn ACTIVE?',True)
s.msg(2,6,600,'isOpen()');s.msg(6,2,655,'Phiên đích ACTIVE?',True)
s.alt(710,1260,1510,'[Hai phiên khác nhau, hợp lệ; chưa chờ thanh toán]','[Phiên không hợp lệ hoặc không thể gộp]')
s.msg(2,8,810,'Chuyển liên kết session về phiên đích (*)')
s.msg(2,7,900,'Gắn bàn nguồn vào phiên đích (*)')
s.msg(2,6,990,'Giữ cả ghi chú nguồn và đích (*)')
s.msg(2,5,1070,'Kết thúc phiên nguồn sau khi gộp (*)')
s.msg(2,1,1175,'Trả phiên đích và các bàn sau gộp',True)
s.msg(1,0,1230,'Hiển thị nhóm bàn cùng một phiên',True)
s.msg(2,1,1365,'Từ chối / hoàn tác; giữ dữ liệu ban đầu',True)
s.msg(1,0,1450,'Hiển thị lý do để kiểm tra lại',True)
s.note(1660,1140,1390,80,'Hai bàn vẫn IN_SERVICE. Giữ đủ order và lịch sử; chỉ thành công khi mọi cập nhật được lưu nhất quán.')
for i,a,b in [(1,320,1490),(2,410,1470),(5,490,565),(6,600,680),(8,810,860),(7,900,950),(6,990,1035),(5,1070,1115)]:s.activation(i,a,b)
seqs.append(s)

# DiningTable values are parameters in merge; do not add lifelines with no messages.
s.roles=s.roles[:3]+s.roles[5:]
s.xs=[130,490,880,1230,1580,1930,2280]
remap={0:0,1:1,2:2,5:3,6:4,7:5,8:6}
items=[]
for kind,data in s.items:
 if kind=='msg':
  a,b,y,label,reply=data;data=(remap[a],remap[b],y,label,reply)
 elif kind=='activation':
  i,a,b=data;data=(remap[i],a,b)
 elif kind=='note':
  x,y,w,h,label=data;data=(1390,y,990,h,label)
 items.append((kind,data))
s.items=items

def build(s):
 W=max(2440,s.xs[-1]+180)
 c=canvas.Canvas(str(OUT/(s.id+'.pdf')),pagesize=(W,H));c.setTitle(s.title)
 svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="white"/>']
 rt=ET.Element('root');ET.SubElement(rt,'mxCell',id='0');ET.SubElement(rt,'mxCell',id='1',parent='0');counter=0
 def cell(value,x,y,w,h,style='text;strokeColor=none;fillColor=none;',id=None):
  nonlocal counter
  counter+=1;id=id or 'v'+str(counter)
  e=ET.SubElement(rt,'mxCell',id=id,value=value,vertex='1',parent='1',style=style+'whiteSpace=wrap;html=0;fontFamily=Arial;fontSize=21;fontColor=#000000;shadow=0;align='+('left' if 'align=left;' in style else 'center')+';verticalAlign=middle;')
  ET.SubElement(e,'mxGeometry',x=str(x),y=str(y),width=str(w),height=str(h),attrib={'as':'geometry'})
  return id
 def text(x,y,label,size=21,anchor='middle',bold=False):
  tw=pdfmetrics.stringWidth(label,'ArialBold' if bold else 'Arial',size)
  left=x-tw/2 if anchor=='middle' else x
  svg.append(f'<rect x="{left-3}" y="{y-size}" width="{tw+6}" height="{size+5}" fill="white"/>')
  c.setFillColor('white');c.rect(left-3,H-y-5,tw+6,size+5,fill=1,stroke=0)
  svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}">{html.escape(label)}</text>')
  c.setFont('ArialBold' if bold else 'Arial',size);c.setFillColor('black')
  (c.drawCentredString if anchor=='middle' else c.drawString)(x,H-y,label)
 def line(x,y,xx,yy,dash=False,xml=True):
  svg.append(f'<line x1="{x}" y1="{y}" x2="{xx}" y2="{yy}" stroke="black" stroke-width="1.7"'+(' stroke-dasharray="7 5"' if dash else '')+'/>')
  c.setStrokeColor('black');c.setLineWidth(1.7);c.setDash([7,5] if dash else []);c.line(x,H-y,xx,H-yy);c.setDash([])
  if xml:
   nonlocal counter
   counter+=1;e=ET.SubElement(rt,'mxCell',id='e'+str(counter),edge='1',parent='1',style='endArrow=none;strokeColor=#000000;'+('dashed=1;' if dash else ''))
   g=ET.SubElement(e,'mxGeometry',relative='1',attrib={'as':'geometry'})
   for a,b,k in [(x,y,'sourcePoint'),(xx,yy,'targetPoint')]:ET.SubElement(g,'mxPoint',x=str(a),y=str(b),attrib={'as':k})
 def rect(x,y,w,h):
  svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" stroke="black" stroke-width="1.5"/>')
  c.setFillColor('white');c.setStrokeColor('black');c.rect(x,H-y-h,w,h,stroke=1,fill=1)
 def circle(x,y,r):
  svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="white" stroke="black" stroke-width="1.8"/>')
  c.setFillColor('white');c.setStrokeColor('black');c.circle(x,H-y,r,fill=1,stroke=1)
 text(45,48,s.title,30,'start',True);cell(s.title,45,15,1800,50,'text;align=left;fontStyle=1;')
 text(45,86,'Nhân viên thao tác trên màn hình quản lý bàn.',20,'start');cell('Nhân viên thao tác trên màn hình quản lý bàn.',45,60,1900,35,'text;align=left;')
 for i,((name,kind,role),x) in enumerate(zip(s.roles,s.xs)):
  if kind=='actor':
   circle(x,144,13);line(x,157,x,198,xml=False);line(x-24,173,x+24,173,xml=False);line(x,198,x-24,226,xml=False);line(x,198,x+24,226,xml=False)
   cell('',x-35,125,70,105,'shape=umlActor;fillColor=#ffffff;strokeColor=#000000;')
   text(x,257,'Nhân viên',21);text(x,282,'chạy bàn',21);cell('Nhân viên\nchạy bàn',x-100,235,200,55)
  else:
   circle(x,165,32)
   if kind=='boundary':
    line(x-64,142,x-64,188,xml=False);line(x-64,165,x-32,165,xml=False)
    cell('',x-32,133,64,64,'ellipse;fillColor=#ffffff;strokeColor=#000000;')
    line(x-64,142,x-64,188);line(x-64,165,x-32,165)
   elif kind=='entity':
    line(x-38,199,x+38,199,xml=False);cell('',x-32,133,64,64,'ellipse;fillColor=#ffffff;strokeColor=#000000;');line(x-38,199,x+38,199)
   else:
    # Counterclockwise curved arrow identifies Control above its circular body.
    svg.append(f'<path d="M {x+16},138 Q {x-3},123 {x-19},139 M {x-19},139 l 14,-1 M {x-19},139 l 4,-12" fill="none" stroke="black" stroke-width="1.8"/>')
    p=c.beginPath();p.moveTo(x+16,H-138);p.curveTo(x+5,H-127,x-8,H-127,x-19,H-139);c.drawPath(p);c.line(x-19,H-139,x-5,H-138);c.line(x-19,H-139,x-15,H-127)
    cell('',x-32,133,64,64,'ellipse;fillColor=#ffffff;strokeColor=#000000;');line(x+16,138,x-19,139);line(x-19,139,x-5,138);line(x-19,139,x-15,127)
   text(x,235,name,23);text(x,270,role,18)
   cell(name,x-160,210,320,34,id='className'+str(i));cell(role,x-160,251,320,34)
  line(x,300,x,1520,True,xml=False)
  cell('',x,300,1,1220,'shape=line;dashed=1;strokeColor=#000000;',id='life'+str(i))
 # Frames behind messages and activation bars.
 for kind,data in s.items:
  if kind=='alt':
   y,split,bottom,good,bad=data
   svg.append(f'<rect x="45" y="{y}" width="{W-90}" height="{bottom-y}" fill="none" stroke="black" stroke-width="1.4"/>');c.rect(45,H-bottom,W-90,bottom-y,stroke=1,fill=0)
   cell('',45,y,W-90,bottom-y,'fillColor=none;strokeColor=#000000;rounded=0;')
   text(68,y+30,'alt',22,'start',True);cell('alt',62,y+5,60,35,'text;align=left;fontStyle=1;')
   for yy,lab in [(y+30,good),(split+35,bad)]:text(1100,yy,lab,21,'start');cell(lab,1090,yy-25,W-1170,35,'text;align=left;fillColor=#ffffff;')
   line(45,split,W-45,split,True)
 for kind,data in s.items:
  if kind=='activation':
   i,y,end=data;x=s.xs[i];rect(x-7,y,14,end-y);cell('',x-7,y,14,end-y,'fillColor=#ffffff;strokeColor=#000000;rounded=0;')
 for kind,data in s.items:
  if kind=='msg':
   a,b,y,label,reply=data;x,xx=s.xs[a],s.xs[b];direction=1 if xx>x else -1
   line(x+7*direction,y,xx-7*direction,y,reply,False)
   end=xx-7*direction
   pts=[(end,y),(end-12*direction,y-5),(end-12*direction,y+5)]
   if reply:
    line(end,y,end-12*direction,y-5,xml=False);line(end,y,end-12*direction,y+5,xml=False)
   else:
    svg.append('<polygon points="'+' '.join(f'{px},{py}' for px,py in pts)+'" fill="black"/>');p=c.beginPath();p.moveTo(end,H-y);p.lineTo(end-12*direction,H-y+5);p.lineTo(end-12*direction,H-y-5);p.close();c.setFillColor('black');c.drawPath(p,fill=1,stroke=0)
   text((x+xx)/2,y-13,label,20)
   counter+=1
   e=ET.SubElement(rt,'mxCell',id='message'+str(counter),edge='1',parent='1',source='life'+str(a),target='life'+str(b),value=label,style=f'edgeStyle=none;endArrow={"open" if reply else "block"};endFill={0 if reply else 1};strokeColor=#000000;fontColor=#000000;fontFamily=Arial;fontSize=20;labelBackgroundColor=#ffffff;exitX=0;entryX=0;exitY={(y-300)/1220};entryY={(y-300)/1220};exitPerimeter=0;entryPerimeter=0;'+('dashed=1;' if reply else ''))
   ET.SubElement(e,'mxGeometry',relative='1',attrib={'as':'geometry'})
  if kind=='note':
   x,y,w,h,label=data;rect(x,y,w,h);cell(label,x,y,w,h,'shape=note;size=15;fillColor=#ffffff;strokeColor=#000000;')
   # Two short lines keep the note readable without shrinking text.
   import textwrap
   for j,t in enumerate(textwrap.wrap(label,width=int(w/10.4))):text(x+14,y+28+j*25,t,20,'start')
 foot='(*) Gộp hai phiên và cách chuyển order là chi tiết cần nhóm xác nhận; xem ../GHI-CHU-CHINH-SUA.txt.' if s.id.startswith('07') else 'Tên lớp theo Class Diagram; TableManagementView là lớp giao diện đề xuất bổ sung.'
 text(45,1570,foot,20,'start');cell(foot,45,1542,2350,40,'text;align=left;')

 # Named mxGraph text styles can override earlier properties. Label alignment
 # is deliberately written last above, after the named `text` style.
 groups=[]
 original=list(rt)
 for i,x in enumerate(s.xs):
  gid='participant'+str(i)
  group=ET.Element('mxCell',id=gid,value='',vertex='1',connectable='0',parent='1',style='group;')
  ET.SubElement(group,'mxGeometry',x=str(x-170),y='120',width='340',height='1400',attrib={'as':'geometry'})
  rt.insert(2+i,group)
  for node in original:
   if node.get('parent')!='1':continue
   geo=node.find('mxGeometry')
   if geo is None:continue
   if node.get('vertex')=='1':
    nx,ny,nw,nh=[float(geo.get(k,'0')) for k in ['x','y','width','height']]
    header=ny<300 and nw<=340 and abs(nx+nw/2-x)<171
    life=node.get('id')=='life'+str(i)
    activation=nw==14 and abs(nx+nw/2-x)<.01 and ny>=300
    if header or life or activation:
     node.set('parent',gid);geo.set('x',str(nx-(x-170)));geo.set('y',str(ny-120))
   elif node.get('edge')=='1' and not node.get('source'):
    pts=list(geo.findall('mxPoint'))
    if pts and all(float(pt.get('y'))<300 and abs(float(pt.get('x'))-x)<100 for pt in pts):
     node.set('parent',gid)
     for pt in pts:pt.set('x',str(float(pt.get('x'))-(x-170)));pt.set('y',str(float(pt.get('y'))-120))
 c.save();svg.append('</svg>');(OUT/(s.id+'.svg')).write_text('\n'.join(svg),encoding='utf-8')
 return rt
