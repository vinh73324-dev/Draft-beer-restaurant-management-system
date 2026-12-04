"""Generate implementation ERD and basic swimlane activity from the exported schema."""
from pathlib import Path
import sys,json,shlex,xml.etree.ElementTree as E
from pypdf import PdfWriter
import diagram_core as g
root=Path(__file__).resolve().parent.parent;out=root/'docs/so-do';g.OUT=out
data=json.loads((out/'schema-relations.json').read_text(encoding='utf-8'))
plain=[shlex.split(x) for x in (out/'schema.plain').read_text(encoding='utf-8').splitlines()]
_,_,gw,gh=plain[0];scale=130;gh=float(gh)*scale
d=g.Diagram('06-schema-relations','Quan hệ CSDL triển khai','Mũi tên từ bảng được tham chiếu đến bảng chứa FK; đây là mô hình vật lý. Tên FK đầy đủ trong schema.sql.',float(gw)*scale+160,gh+220)
positions={}
for p in plain:
 if p[0]=='node':
  _,name,x,y,w,h,*_=p;x,y,w,h=map(float,(x,y,w,h));positions[name]=(80+x*scale-w*scale/2,150+gh-y*scale-h*scale/2,w*scale,h*scale)
  label=next(n['label'] for n in data['nodes'] if n['name']==name)
  d.node(name,label,*positions[name],size=16)
for p in plain:
 if p[0]=='edge':
  a,b,n=p[1],p[2],int(p[3]);pts=[(80+float(p[4+i*2])*scale,150+gh-float(p[5+i*2])*scale) for i in range(n)]
  d.edge(a,b,points=pts)
g.render(d)
a=g.Diagram('07-activity-goi-mon','Quy trình gọi món','Swimlane cơ bản; đen trắng; luồng xác nhận trước khi gửi bếp/quầy.',1500,2050)
for i,name in enumerate(['Khách hàng','Nhân viên chạy bàn','Hệ thống POS']):a.node('lane'+str(i),name,30+i*480,140,480,1850,'lane',size=24)
def node(id,text,col,y,w=330,h=110,kind='round'):a.node(id,text,105+480*col+(330-w)/2,y,w,h,kind,size=23)
node('start','',0,225,36,36,'start');node('request','Yêu cầu gọi món\n(xem menu, hỏi tư vấn)',0,330)
node('advise','Tiếp cận và tư vấn món',1,330);node('record','Ghi nhận món, số lượng,\nđơn vị và ghi chú',1,530);node('read','Đọc lại yêu cầu\nđể khách xác nhận',1,750)
node('confirm','Xác nhận\nyêu cầu?',0,725,250,160,'diamond');node('adjust','Yêu cầu điều chỉnh',0,1040);node('update','Cập nhật yêu cầu',1,1040)
node('input','Lưu lượt gọi món nháp\ntrong phiên đang phục vụ',1,1270);node('validate','Kiểm giá / món còn bán;\nlưu snapshot và đơn nháp',2,1270)
node('send','Xác nhận gửi bếp / quầy',1,1490);node('save','Kiểm lại tình trạng;\nDRAFT → SENT theo station',2,1490);node('notify','Thông báo đã ghi nhận\nvà theo dõi tiến độ',1,1720);node('end','',1,1900,44,44,'end')
for u,v in [('start','request'),('request','advise'),('advise','record'),('record','read'),('read','confirm'),('adjust','update'),('update','read'),('input','validate'),('validate','send'),('send','save'),('save','notify'),('notify','end')]:
 points=None
 if (u,v)==('update','read'):points=[(915,1095),(960,1095),(960,805),(915,805)]
 if (u,v)==('validate','send'):points=[(1230,1380),(1230,1430),(750,1430),(750,1490)]
 if (u,v)==('save','notify'):points=[(1230,1600),(1230,1775),(915,1775)]
 a.edge(u,v,points=points)
a.edge('confirm','adjust','[Không]',label_position=(330,980));a.edge('confirm','input','[Có]',points=[(395,805),(450,805),(450,1325),(585,1325)],label_position=(490,1200))
g.render(a)
u=g.Diagram('08-usecase-tong-quat','Use Case tổng quát','Một biểu đồ tổng quát; chức năng con được giải thích ở traceability.csv. Không hiển thị mã UC trên hình.',2000,2000)
u.node('system','Hệ thống quản lý phục vụ bàn nhà hàng bia hơi',370,140,1260,1750,'boundary',size=23)
u.node('waiter','Nhân viên\nchạy bàn',40,850,200,190,'actor',size=24);u.node('cashier','Thu ngân',1750,1250,180,190,'actor',size=24);u.node('station','Bếp / Quầy',1750,650,180,190,'actor',size=24)
names=['Đăng nhập và nhận ca','Xem bàn, mở phiên phục vụ','Chuyển bàn và gộp phiên','Tra cứu thực đơn, lập phiếu gọi món','Gửi, gọi thêm, điều chỉnh và hủy món','Theo dõi và xác nhận phục vụ món','Ghi nhận yêu cầu và xử lý sự cố','Xem tạm tính và gửi yêu cầu thanh toán','Theo dõi kết quả và kết thúc phục vụ','Dọn bàn và xác nhận sẵn sàng','Bàn giao và tiếp nhận ca','Xem báo cáo và lịch sử ca']
for i,text in enumerate(names):
 u.node('uc'+str(i),text,490,250+i*125,650,90,'ellipse',size=23);u.edge('waiter','uc'+str(i),arrow=False)
u.node('progress','Cập nhật món theo station\nvà duyệt đổi/hủy',1230,700,330,140,'ellipse',size=22);u.edge('station','progress',arrow=False)
u.node('review','Đối soát và xác nhận / từ chối\nyêu cầu thanh toán',1230,1320,330,140,'ellipse',size=22);u.edge('cashier','review',arrow=False)
g.render(u)
g.drawio([d,a,u]);extra=E.parse(out/'Tuyen-so-do.drawio').getroot();base=E.parse(out/'PTTKHT-FullProduct.drawio').getroot()
for di in list(base):
 if di.get('id') in [d.id,a.id,u.id]:base.remove(di)
for di in extra:base.append(di)
E.ElementTree(base).write(out/'PTTKHT-FullProduct.drawio',encoding='utf-8',xml_declaration=True)
(out/'Tuyen-so-do.drawio').replace(out/'ERD-Activity-UseCase.drawio')
pdf=PdfWriter()
for di in base:
 p=out/(di.get('id')+'.pdf')
 if p.exists():pdf.append(str(p))
pdf.write(out/'So-do-trien-khai.pdf')
(out/'index.html').write_text('<!doctype html><html lang="vi"><meta charset="utf-8"><title>Sơ đồ PTTKHT</title><style>body{font:16px Arial;margin:30px}img{max-width:100%}section{margin:40px 0}</style><h1>Sơ đồ sản phẩm PTTKHT</h1>'+''.join('<section><h2>'+x.stem+'</h2><img src="'+x.name+'"></section>' for x in sorted(out.glob('*.svg')))+'</html>',encoding='utf-8')
print('Extended diagrams:',len(base),'pages')
