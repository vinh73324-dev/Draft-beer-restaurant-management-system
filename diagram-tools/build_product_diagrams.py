from pathlib import Path
import sys,shutil,xml.etree.ElementTree as E,json
root=Path(__file__).resolve().parent.parent;tools=root/'diagram-tools';out=root/'docs/so-do';out.mkdir(parents=True,exist_ok=True)
sys.path[:0]=[str(tools),str(root/'backend')]
import diagram_core as g,sequence_core as q
g.OUT=out;q.OUT=out
ds=[]
d=g.Diagram('01-kien-truc','Kiến trúc sản phẩm toàn nhóm','Một backend - Một database - Ranh giới theo nghiệp vụ',1800,1050)
for id,text,x,y,w,h in [('ui','React + TypeScript\nBàn | Menu / Phiếu nháp | Món | Thu ngân | Giao ca',100,150,1600,120),('api','FastAPI / Pydantic\nBearer + quyền + Idempotency-Key + validation',100,350,1600,100),('service','Application services\nBàn / Phiên | Order | Món / Sự cố | Payment | Handover',100,540,1000,140),('domain','Domain\nEntity + quy tắc trạng thái / version',1200,540,500,140),('repo','Repository + Transaction\nMột hàng khóa, rollback và idempotency trong cùng Session',100,770,1000,140),('db','MySQL / InnoDB\nFK, unique, check; lịch sử liên kết\nSQLite chỉ dùng chạy nhanh',1200,770,500,140)]:d.node(id,text,x,y,w,h,size=24)
for a,b in [('ui','api'),('api','service'),('service','domain'),('service','repo'),('repo','db')]:d.edge(a,b)
ds.append(d)
groups=[('Quản lý tài khoản và ca',['Đăng nhập','Nhận ca / khu vực','Bàn giao và kết thúc ca']),('Quản lý bàn',['Xem trạng thái','Mở phiên','Chuyển bàn','Gộp phiên']),('Quản lý thực đơn và gọi món',['Tra cứu thực đơn','Lập / gọi thêm phiếu','Gửi bếp / quầy','Điều chỉnh / hủy']),('Theo dõi và phục vụ món',['Theo dõi tiến độ','Nhận và giao đủ món','Ghi yêu cầu chăm sóc']),('Xử lý thanh toán',['Xem tạm tính','Gửi / hủy yêu cầu','Xác nhận / từ chối','Theo dõi kết quả']),('Kết thúc phục vụ',['Kết thúc phiên','Xem bàn chờ dọn','Xác nhận đã dọn']),('Xử lý sự cố',['Ghi nhận / phân loại','Phối hợp xử lý','Lưu kết quả / lịch sử']),('Lập báo cáo ca',['Thống kê bàn / phiên / khách','Tổng hợp yêu cầu','Xuất CSV chi tiết'])]
d=g.Diagram('02-bfd','Phân rã chức năng toàn sản phẩm','Ba cấp; tên động từ; mã truy vết ở tài liệu riêng',2680,1180);d.node('root','Quản lý phục vụ bàn nhà hàng bia hơi',850,150,1000,90,size=28)
for i,(name,children) in enumerate(groups):
 x=30+i*330;d.node('g'+str(i),name,x,350,300,100,size=23);d.edge('root','g'+str(i),arrow=False,points=[(1350,240),(1350,290),(x+150,290),(x+150,350)])
 for j,text in enumerate(children):d.node(f'n{i}_{j}',text,x,530+j*140,300,95,size=21);d.edge('g'+str(i),f'n{i}_{j}',arrow=False,points=[(x+150,450),(x+150,480),(x+10,480),(x+10,577+j*140),(x+30,577+j*140)])
ds.append(d)
from app.domain.models import Base
alltables=list(Base.metadata.sorted_tables)
for start in range(0,len(alltables),4):
 batch=alltables[start:start+4];d=g.Diagram('schema-'+str(start//4+1),'Schema thực tế - nhóm '+str(start//4+1),'PK/FK ghi rõ; bảng ngoài trang được tham chiếu bằng tên. Xem schema.sql để có DDL đầy đủ.',1900,1560)
 for i,t in enumerate(batch):
  x=70+(i%2)*930;y=150+(i//2)*700
  cols=[]
  for c in t.columns:
   fk=next(iter(c.foreign_keys),None);cols.append(('PK ' if c.primary_key else '')+c.name+': '+str(c.type)+((' -> '+fk.target_fullname) if fk else '')+(' [null]' if c.nullable else ''))
  text=t.name+'\n\n'+'\n'.join(cols);d.node(t.name,text,x,y,850,620,size=20)
 ds.append(d)
for d in ds:g.render(d)
g.drawio(ds);(out/'Tuyen-so-do.drawio').replace(out/'Kien-truc-BFD-Schema.drawio')

seqs=[]
s=q.Sequence('03-sequence-order','Tạo và gửi một lượt gọi món',[(':MenuItem','entity','giá hiện hành'),(':CustomerOrder','entity','phiếu mới'),(':OrderItem','entity','dòng món')]);s.roles[1]=(':OrderView','boundary','');s.roles[2]=(':OrderService','control','')
for a,b,y,label,reply in [(0,1,320,'Chọn món, số lượng và ghi chú',False),(1,2,410,'create_order(session, lines, key)',False),(2,3,500,'Kiểm món còn bán và snapshot giá',False),(3,2,570,'Giá / tình trạng',True),(2,4,720,'Tạo lượt mới và origin_session_id',False),(2,5,820,'Lưu qty / unit_price / note / DRAFT',False),(2,1,940,'Commit phiếu nháp',True),(0,1,1060,'Xác nhận gửi bếp / quầy',False),(1,2,1140,'send_order(order, version, key)',False),(2,5,1230,'Kiểm lại món; DRAFT -> SENT theo station',False),(2,1,1350,'Kết quả gửi hoặc lỗi giữ nguyên',True),(1,0,1450,'Hiển thị trạng thái từng món',True)]:s.msg(a,b,y,label,reply)
s.note(1110,630,1200,65,'Khóa giao dịch; cùng key / payload trả kết quả cũ. Lỗi ở bất kỳ bước nào rollback toàn bộ.');seqs.append(s)
s=q.Sequence('04-sequence-payment','Thu ngân đối soát yêu cầu thanh toán',[(':TableSession','entity','phiên đang mở'),(':PaymentRequest','entity','yêu cầu PENDING'),(':OrderItem','entity','các lượt gọi')]);s.roles[0]=('Thu ngân','actor','');s.roles[1]=(':PaymentView','boundary','');s.roles[2]=(':PaymentService','control','')
for a,b,y,label,reply in [(0,1,320,'Đối chiếu và xác nhận / từ chối',False),(1,2,410,'review_payment(id, amount, revision, key)',False),(2,3,500,'Kiểm ACTIVE và version',False),(2,4,600,'Kiểm PENDING và bill_revision',False),(2,5,700,'Tính lại tổng và kiểm món chưa xong',False),(5,2,790,'Tổng tiền Decimal / công việc còn chờ',True),(2,4,940,'CONFIRMED hoặc REJECTED + người / giờ / lý do',False),(2,3,1060,'Tăng version; không tự đóng phiên',False),(2,1,1210,'Commit hoặc từ chối và rollback',True),(1,0,1340,'Hiển thị kết quả chính thức',True)]:s.msg(a,b,y,label,reply)
s.note(1110,1400,1180,90,'Chỉ CASHIER được review. Chưa khớp revision / amount thì không confirm. Kết thúc và dọn là các bước riêng.');seqs.append(s)
s=q.Sequence('05-sequence-handover','Tiếp nhận bàn giao hai bước',[(':Handover','entity','phiếu bàn giao'),(':TableSession','entity','các phiên nguồn'),(':Shift','entity','ca giao / nhận')]);s.roles[0]=('Nhân viên nhận ca','actor','');s.roles[1]=(':HandoverView','boundary','');s.roles[2]=(':HandoverService','control','')
for a,b,y,label,reply in [(0,1,320,'Đọc việc còn chờ và xác nhận nhận',False),(1,2,410,'handover_accept(id, key)',False),(2,3,500,'Kiểm người nhận / PENDING',False),(2,4,620,'Đọc snapshot hiện tại và quyền khu vực',False),(4,2,720,'Nội dung và version từng phiên',True),(2,3,850,'So sánh snapshot đã gửi',False),(2,4,980,'Chuyển assigned_to; giữ order / task / tiền',False),(2,5,1080,'Kết thúc ca giao; nhận ca nếu chưa có',False),(2,3,1190,'ACCEPTED và accepted_at',False),(2,1,1320,'Commit toàn bộ hoặc lỗi không đổi trách nhiệm',True),(1,0,1450,'Hiển thị kết quả tiếp nhận',True)]:s.msg(a,b,y,label,reply)
seqs.append(s)
mx=E.Element('mxfile',host='app.diagrams.net')
for s in seqs:
 for ix in [1,2]:s.activation(ix,320,1490)
 rt=q.build(s);di=E.SubElement(mx,'diagram',id=s.id,name=s.title);model=E.SubElement(di,'mxGraphModel',grid='1',gridSize='10',page='1',pageWidth='2440',pageHeight='1620');model.append(rt)
E.ElementTree(mx).write(out/'Sequence-toan-san-pham.drawio',encoding='utf-8',xml_declaration=True)
from pypdf import PdfWriter
pdf=PdfWriter()
for d in ds:pdf.append(str(out/(d.id+'.pdf')))
for s in seqs:pdf.append(str(out/(s.id+'.pdf')))
pdf.write(out/'So-do-trien-khai.pdf')
# Combined editable source.
combined=E.parse(out/'Kien-truc-BFD-Schema.drawio').getroot()
for di in mx:combined.append(di)
E.ElementTree(combined).write(out/'PTTKHT-FullProduct.drawio',encoding='utf-8',xml_declaration=True)
(out/'index.html').write_text('<!doctype html><html lang="vi"><meta charset="utf-8"><title>Sơ đồ triển khai</title><style>body{font:16px Arial;margin:30px}img{max-width:100%}section{margin:40px 0}</style><h1>Sơ đồ sản phẩm PTTKHT</h1>'+''.join('<section><h2>'+x.stem+'</h2><img src="'+x.name+'"></section>' for x in sorted(out.glob('*.svg')))+'</html>',encoding='utf-8')
print('Generated',len(ds)+len(seqs),'vector pages and editable source')
