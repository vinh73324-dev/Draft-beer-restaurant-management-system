from pathlib import Path
from dataclasses import dataclass
import html, json, math, textwrap, xml.etree.ElementTree as ET
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT=Path(__file__).resolve().parent.parent/'docs'/'so-do';OUT.mkdir(parents=True,exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBold','C:/Windows/Fonts/arialbd.ttf'))

@dataclass
class Node:
    id:str; text:str; x:float; y:float; w:float; h:float; kind:str='rect'; fill:str='#ffffff'; size:int=18

class Diagram:
    def __init__(self,id,title,subtitle,w=1500,h=900):
        self.id,self.title,self.subtitle,self.w,self.h=id,title,subtitle,w,h
        self.nodes=[];self.edges=[]
    def node(self,id,text,x,y,w,h,kind='rect',fill='#ffffff',size=18):
        self.nodes.append(Node(id,text,x,y,w,h,kind,'#000000' if kind=='start' else '#ffffff',size));return id
    def edge(self,a,b,label='',arrow=True,dashed=False,points=None,label_position=None):
        self.edges.append({'a':a,'b':b,'label':label,'arrow':arrow,'dashed':dashed,'points':points,'label_position':label_position})
    def path(self,e):
        if e['points']:return e['points']
        a=next(n for n in self.nodes if n.id==e['a']);b=next(n for n in self.nodes if n.id==e['b'])
        ax,ay=a.x+a.w/2,a.y+a.h/2;bx,by=b.x+b.w/2,b.y+b.h/2
        if a.kind=='actor':
            hinge=a.x+a.w+25 if bx>ax else a.x-25
            return [(ax+(25 if bx>ax else -25),a.y+50),(hinge,a.y+50),(b.x if bx>ax else b.x+b.w,by)]
        if b.kind=='actor':
            return [(a.x+a.w if bx>ax else a.x,ay),(bx+(-25 if bx>ax else 25),b.y+50)]
        if abs(bx-ax)>abs(by-ay):
            return [(a.x+a.w if bx>ax else a.x,ay),(b.x if bx>ax else b.x+b.w,by)]
        return [(ax,a.y+a.h if by>ay else a.y),(bx,b.y if by>ay else b.y+b.h)]

def lines(text,width,size,font='Arial'):
    result=[]
    for paragraph in text.split('\n'):
        current=''
        for word in paragraph.split():
            candidate=(current+' '+word).strip()
            if pdfmetrics.stringWidth(candidate,font,size)>width and current:result.append(current);current=word
            else:current=candidate
        result.append(current)
    return result

def render(d,c=None):
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{d.w}" height="{d.h}" viewBox="0 0 {d.w} {d.h}">',
         '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#000000"/></marker><marker id="generalization" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" orient="auto-start-reverse"><path d="M 1 1 L 11 6 L 1 11 z" fill="white" stroke="black"/></marker></defs>',f'<rect width="{d.w}" height="{d.h}" fill="white"/>']
    own=c is None
    if own:c=canvas.Canvas(str(OUT/(d.id+'.pdf')),pagesize=(d.w,d.h))
    else:c.setPageSize((d.w,d.h))
    c.setTitle(d.title)
    def txt(x,y,text,size=18,color='#000000',anchor='start',bold=False):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{html.escape(text)}</text>')
        c.setFillColor(color);c.setFont('ArialBold' if bold else 'Arial',size)
        (c.drawCentredString if anchor=='middle' else c.drawString)(x,d.h-y,text)
    txt(40,49,d.title,28,bold=True);txt(40,82,d.subtitle,17,'#000000')
    # Background boundaries/lanes behind edges and nodes.
    ordered=sorted(d.nodes,key=lambda n:0 if n.kind in ('boundary','lane','frame') else 1)
    for n in ordered:
        if n.kind not in ('boundary','lane','frame'):continue
        dash='stroke-dasharray="8 5"' if n.kind=='frame' else ''
        svg.append(f'<rect x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" fill="{n.fill}" stroke="#000000" {dash}/>')
        c.setStrokeColor('#000000');c.setFillColor(n.fill);c.setDash([8,5] if n.kind=='frame' else []);c.rect(n.x,d.h-n.y-n.h,n.w,n.h,fill=1,stroke=1);c.setDash([])
        txt(n.x+14,n.y+28,n.text,n.size,bold=True)
    for e in d.edges:
        points=d.path(e);coords=' '.join(f'{x},{y}' for x,y in points)
        svg.append(f'<polyline points="{coords}" fill="none" stroke="#000000" stroke-width="1.7"'+(' stroke-dasharray="7 5"' if e['dashed'] else '')+((' marker-end="url(#generalization)"' if e['arrow']=='generalization' else ' marker-end="url(#arrow)"') if e['arrow'] else '')+'/>')
        c.setStrokeColor('#000000');c.setLineWidth(1.7);c.setDash([7,5] if e['dashed'] else [])
        for (x,y),(xx,yy) in zip(points,points[1:]):c.line(x,d.h-y,xx,d.h-yy)
        c.setDash([])
        if e['arrow']:
            (px,py),(x,y)=points[-2:];angle=math.atan2(y-py,x-px);p=c.beginPath();p.moveTo(x,d.h-y)
            for a in (angle+2.7,angle-2.7):p.lineTo(x+10*math.cos(a),d.h-y-10*math.sin(a))
            p.close();c.setFillColor('#ffffff' if e['arrow']=='generalization' else '#000000');c.drawPath(p,fill=1,stroke=1 if e['arrow']=='generalization' else 0)
        if e['label']:
            (x,y),(xx,yy)=points[len(points)//2-1:len(points)//2+1]
            tx,ty=e.get('label_position') or ((x+xx)/2,(y+yy)/2-12)
            for i,l in enumerate(e['label'].split('\n')):txt(tx,ty+i*21,l,16,anchor='middle')
    for n in ordered:
        if n.kind in ('boundary','lane','frame'):continue
        c.setStrokeColor('#000000');c.setFillColor(n.fill);c.setLineWidth(1.4)
        if n.kind=='text':pass
        elif n.kind=='lifeline':
            svg.append(f'<line x1="{n.x}" y1="{n.y}" x2="{n.x}" y2="{n.y+n.h}" stroke="#000000" stroke-dasharray="6 5"/>');c.setDash([6,5]);c.line(n.x,d.h-n.y,n.x,d.h-n.y-n.h);c.setDash([])
        elif n.kind=='actor':
            cx=n.x+n.w/2;cy=n.y+20
            svg.append(f'<g fill="none" stroke="#000000" stroke-width="2"><circle cx="{cx}" cy="{cy}" r="13"/><path d="M{cx},{cy+13}v42 m-25,-25 h50 M{cx},{cy+55}l-23,29 M{cx},{cy+55}l23,29"/></g>')
            c.circle(cx,d.h-cy,13);c.line(cx,d.h-cy-13,cx,d.h-cy-55);c.line(cx-25,d.h-cy-30,cx+25,d.h-cy-30);c.line(cx,d.h-cy-55,cx-23,d.h-cy-84);c.line(cx,d.h-cy-55,cx+23,d.h-cy-84)
        elif n.kind in ('start','end'):
            cx,cy=n.x+n.w/2,n.y+n.h/2;r=min(n.w,n.h)/2
            svg.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{n.fill}" stroke="#000000" stroke-width="2"/>');c.circle(cx,d.h-cy,r,fill=1)
            if n.kind=='end':svg.append(f'<circle cx="{cx}" cy="{cy}" r="{r-6}" fill="#000000"/>');c.setFillColor('#000000');c.circle(cx,d.h-cy,r-6,fill=1,stroke=0)
        elif n.kind=='diamond':
            points=[(n.x+n.w/2,n.y),(n.x+n.w,n.y+n.h/2),(n.x+n.w/2,n.y+n.h),(n.x,n.y+n.h/2)]
            svg.append(f'<polygon points="'+ ' '.join(f'{x},{y}' for x,y in points)+f'" fill="{n.fill}" stroke="#000000"/>')
            p=c.beginPath();p.moveTo(points[0][0],d.h-points[0][1])
            for x,y in points[1:]:p.lineTo(x,d.h-y)
            p.close();c.drawPath(p,fill=1)
        elif n.kind=='ellipse':
            svg.append(f'<ellipse cx="{n.x+n.w/2}" cy="{n.y+n.h/2}" rx="{n.w/2}" ry="{n.h/2}" fill="{n.fill}" stroke="#000000"/>');c.ellipse(n.x,d.h-n.y-n.h,n.x+n.w,d.h-n.y,fill=1)
        else:
            svg.append(f'<rect x="{n.x}" y="{n.y}" width="{n.w}" height="{n.h}" rx="{12 if n.kind=="round" else 3}" fill="{n.fill}" stroke="#000000"/>');c.roundRect(n.x,d.h-n.y-n.h,n.w,n.h,12 if n.kind=='round' else 3,fill=1)
        if n.kind in ('lifeline','start','end'):continue
        ls=lines(n.text,n.w-30,n.size,'ArialBold' if n.kind in ('rect','round') else 'Arial')
        if n.kind=='actor':y=n.y+138
        elif n.kind=='text':y=n.y+24
        else:y=n.y+(n.h-len(ls)*n.size*1.3)/2+n.size
        for i,l in enumerate(ls):txt(n.x+n.w/2,y+i*n.size*1.3,l,n.size,anchor='middle',bold=n.kind in ('rect','round'))
    c.showPage()
    if own:c.save()
    svg.append('</svg>');(OUT/(d.id+'.svg')).write_text('\n'.join(svg),encoding='utf-8')
    return '\n'.join(svg)

def drawio(ds):
    root=ET.Element('mxfile',host='app.diagrams.net',version='24.7.17')
    for d in ds:
        diag=ET.SubElement(root,'diagram',id=d.id,name=d.title);model=ET.SubElement(diag,'mxGraphModel',dx=str(d.w),dy=str(d.h),grid='1',gridSize='10',page='1',pageWidth=str(d.w),pageHeight=str(d.h));rt=ET.SubElement(model,'root');ET.SubElement(rt,'mxCell',id='0');ET.SubElement(rt,'mxCell',id='1',parent='0')
        for n in [Node('title',d.title,30,15,d.w-60,50,'text',size=28),Node('subtitle',d.subtitle,30,60,d.w-60,40,'text',size=17)]+d.nodes:
            shape={'actor':'shape=umlActor;','ellipse':'ellipse;','round':'rounded=1;arcSize=15;','diamond':'rhombus;','text':'text;strokeColor=none;fillColor=none;','start':'ellipse;fillColor=#000000;','end':'shape=endState;','lifeline':'shape=line;dashed=1;','boundary':'rounded=0;verticalAlign=top;align=left;','lane':'swimlane;startSize=44;','frame':'rounded=0;dashed=1;verticalAlign=top;align=left;'}.get(n.kind,'rounded=0;')
            style=f'align=center;verticalAlign=middle;{shape}whiteSpace=wrap;html=0;fontFamily=Arial;fontSize={n.size};fillColor={n.fill};strokeColor=#000000;fontColor=#000000;shadow=0;'
            gx,gy,gw,gh=n.x,n.y,n.w,n.h
            value=n.text
            if n.kind=='actor':
                gx,gw,gh=n.x+n.w/2-35,70,105
                value=''
                label=ET.SubElement(rt,'mxCell',id=n.id+'_label',value=n.text,style=f'text;html=0;whiteSpace=wrap;align=center;verticalAlign=top;spacingTop=0;fontFamily=Arial;fontSize={n.size};fillColor=none;strokeColor=none;fontColor=#000000;',vertex='1',parent='1')
                ET.SubElement(label,'mxGeometry',x=str(n.x),y=str(n.y+112),width=str(n.w),height='75',attrib={'as':'geometry'})
            cell=ET.SubElement(rt,'mxCell',id=n.id,value=value,style=style,vertex='1',parent='1');ET.SubElement(cell,'mxGeometry',x=str(gx),y=str(gy),width=str(gw),height=str(gh),attrib={'as':'geometry'})
        for i,e in enumerate(d.edges):
            st=f'edgeStyle=orthogonalEdgeStyle;rounded=0;html=0;fontFamily=Arial;fontSize=16;endArrow={"block" if e["arrow"]=="generalization" else "classic" if e["arrow"] else "none"};endFill={0 if e["arrow"]=="generalization" else 1};strokeColor=#000000;fontColor=#000000;'+('dashed=1;' if e['dashed'] else '')
            pts=d.path(e)
            attrs={}
            # Attach normal connectors to shapes so they follow drag edits in diagrams.net.
            # Sequence messages retain explicit time coordinates along the lifelines.
            if not d.id.startswith(('05-','06-','07-')):
                for key,node_id,point,prefix in [('source',e['a'],pts[0],'exit'),('target',e['b'],pts[-1],'entry')]:
                    node=next(n for n in d.nodes if n.id==node_id)
                    if node.w and node.h:
                        attrs[key]=node_id
                        nx,ny,nw,nh=node.x,node.y,node.w,node.h
                        if node.kind=='actor':nx,nw,nh=node.x+node.w/2-35,70,105
                        st+=f'{prefix}X={(point[0]-nx)/nw};{prefix}Y={(point[1]-ny)/nh};{prefix}Perimeter=0;'
                st=st.replace('edgeStyle=orthogonalEdgeStyle;','edgeStyle=none;')
            cell=ET.SubElement(rt,'mxCell',id=f'edge{i}',value='' if e.get('label_position') else e['label'],style=st,edge='1',parent='1',attrib=attrs)
            geo=ET.SubElement(cell,'mxGeometry',relative='1',attrib={'as':'geometry'})
            pts=d.path(e)
            # Explicit coordinates make sequence/lane geometry identical across exports.
            ET.SubElement(geo,'mxPoint',x=str(pts[0][0]),y=str(pts[0][1]),attrib={'as':'sourcePoint'})
            ET.SubElement(geo,'mxPoint',x=str(pts[-1][0]),y=str(pts[-1][1]),attrib={'as':'targetPoint'})
            arr=ET.SubElement(geo,'Array',attrib={'as':'points'})
            for x,y in pts[1:-1]:ET.SubElement(arr,'mxPoint',x=str(x),y=str(y))
            if e.get('label_position'):
                x,y=e['label_position'];lc=ET.SubElement(rt,'mxCell',id=f'label{i}',value=e['label'],style='text;html=0;whiteSpace=wrap;fontFamily=Arial;fontSize=16;align=center;strokeColor=none;fillColor=none;',vertex='1',parent='1');ET.SubElement(lc,'mxGeometry',x=str(x-140),y=str(y-18),width='280',height='55',attrib={'as':'geometry'})
    ET.ElementTree(root).write(OUT/'Tuyen-so-do.drawio',encoding='utf-8',xml_declaration=True)
