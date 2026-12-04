"""Targeted sequence changes for table transactions; use after the two other builders."""
from pathlib import Path
import xml.etree.ElementTree as E
from pypdf import PdfWriter
import sequence_core as q
out=Path(__file__).resolve().parent.parent/'docs/so-do';q.OUT=out
seqs=[]
s=q.Sequence('09-sequence-open','Mở phiên có kiểm tra đồng thời',[(':DiningTable','entity','bàn được chọn'),(':TableSession','entity','phiên mới'),(':SessionTable','entity','liên kết mới')])
for a,b,y,label,reply in [(0,1,320,'Chọn bàn, số khách và lưu ý',False),(1,2,410,'open_table(table, version, key)',False),(2,3,510,'Kiểm quyền, ca, version, EMPTY và sức chứa',False),(3,2,600,'Kết quả kiểm tra dưới khóa giao dịch',True),(2,4,740,'Tạo ACTIVE, người mở / phụ trách, thời điểm',False),(2,5,850,'Lưu linked_at và active_occupancy unique table',False),(2,3,980,'EMPTY -> IN_SERVICE; tăng version',False),(2,1,1160,'Commit tất cả và trả phiên',True),(1,0,1300,'Hiển thị bàn đang phục vụ',True)]:s.msg(a,b,y,label,reply)
s.note(1110,1370,1200,100,'Nếu bàn vừa đổi, version cũ hoặc lỗi ghi dữ liệu: rollback toàn bộ. Một bàn không có hai occupancy.');seqs.append(s)
s=q.Sequence('10-sequence-transfer','Chuyển nhóm bàn giữ phiên và order',[(':TableSession','entity','phiên đang phục vụ'),(':DiningTable','entity','bàn đích'),(':SessionTable','entity','liên kết lịch sử')])
for a,b,y,label,reply in [(0,1,320,'Chọn bàn đích và xác nhận',False),(1,2,410,'transfer(session, target, versions, key)',False),(2,3,510,'Kiểm người phụ trách, ACTIVE và chưa khóa tiền',False),(2,4,620,'Kiểm quyền khu vực, version, EMPTY và đủ chỗ',False),(2,5,760,'Giải phóng mọi link nguồn; lưu released_at',False),(2,4,890,'Bàn nguồn CLEANING; đích IN_SERVICE',False),(2,5,1000,'Tạo link đích cùng session, cập nhật occupancy',False),(2,3,1110,'Tăng version; giữ nguyên orders / tasks',False),(2,1,1250,'Commit hoặc rollback toàn bộ',True),(1,0,1400,'Hiển thị kết quả / lý do xung đột',True)]:s.msg(a,b,y,label,reply)
seqs.append(s)
s=q.Sequence('11-sequence-merge','Gộp phiên bảo toàn dữ liệu nguồn',[(':TableSession','entity','phiên nguồn'),(':TableSession','entity','phiên đích'),(':SessionTable','entity','liên kết bàn'),(':CustomerOrder','entity','các lượt nguồn')])
for a,b,y,label,reply in [(0,1,320,'Chọn phiên nguồn và phiên đích giữ lại',False),(1,2,410,'merge(source, target, versions, key)',False),(2,3,510,'Kiểm ACTIVE, version, người phụ trách và bill',False),(2,4,610,'Kiểm tương tự; tổng khách <= sức chứa nhóm',False),(2,5,750,'Release link nguồn, link bàn về đích, giữ lịch sử',False),(2,6,870,'Đổi session_id; giữ origin_session_id',False),(2,4,990,'Chuyển tasks; cộng khách; giữ cả ghi chú',False),(2,3,1100,'status = MERGED; merged_into = đích',False),(2,4,1200,'Tăng version và bill_revision',False),(2,1,1320,'Commit hoặc rollback mọi thay đổi',True),(1,0,1450,'Hiển thị nhóm bàn và đủ các lượt gọi',True)]:s.msg(a,b,y,label,reply)
seqs.append(s)
base=E.parse(out/'PTTKHT-FullProduct.drawio').getroot();native=E.Element('mxfile',host='app.diagrams.net')
for s in seqs:
 for i in (1,2):s.activation(i,320,1490)
 rt=q.build(s);di=E.Element('diagram',id=s.id,name=s.title);model=E.SubElement(di,'mxGraphModel',grid='1',gridSize='10',page='1',pageWidth='2440',pageHeight='1620');model.append(rt)
 for old in list(base):
  if old.get('id')==s.id:base.remove(old)
 base.append(di);native.append(di)
E.ElementTree(native).write(out/'Sequence-ban.drawio',encoding='utf-8',xml_declaration=True)
E.ElementTree(base).write(out/'PTTKHT-FullProduct.drawio',encoding='utf-8',xml_declaration=True)
pdf=PdfWriter()
for di in base:
 p=out/(di.get('id')+'.pdf')
 if p.exists():pdf.append(str(p))
pdf.write(out/'So-do-trien-khai.pdf')
(out/'index.html').write_text('<!doctype html><html lang="vi"><meta charset="utf-8"><title>Sơ đồ PTTKHT</title><style>body{font:16px Arial;margin:30px}img{max-width:100%}section{margin:40px 0}</style><h1>Sơ đồ sản phẩm PTTKHT</h1>'+''.join('<section><h2>'+x.stem+'</h2><img src="'+x.name+'"></section>' for x in sorted(out.glob('*.svg')))+'</html>',encoding='utf-8')
print('Final editable collection:',len(base),'pages')
