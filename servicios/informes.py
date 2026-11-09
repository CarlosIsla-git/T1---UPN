"""Impresión del estado visible de Gestión de pedidos en PDF o Word."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
from xml.sax.saxutils import escape

COLUMNS=['Código','Cliente','Ciudad','Peso (kg)','Prioridad','Costo (S/)']

def resumen(pedidos):
    return [str(len(pedidos)),f"S/ {sum(p['Costo'] for p in pedidos):,.2f}",f"{sum(p['Peso'] for p in pedidos):,.2f} kg",str(sum(p['Prioridad']=='Alta' for p in pedidos))]

def filas(pedidos):
    return [[p['Codigo'],p['Cliente'],p['Ciudad'],f"{p['Peso']:.2f}",p['Prioridad'],f"{p['Costo']:,.2f}"] for p in pedidos]

def generar(path,pedidos,*,todos=None,filtro='',usuario='',fecha=None):
    pedidos=[dict(p) for p in pedidos]
    todos=[dict(p) for p in (todos if todos is not None else pedidos)]
    fecha=fecha or datetime.now(timezone(timedelta(hours=-5))).strftime('%d/%m/%Y %H:%M')
    metadata=f"Emitido: {fecha} (hora de Lima)"+(f" | Usuario: {usuario}" if usuario else '')
    scope=f"Filtro de cliente: {filtro or 'Sin filtro'} | {len(pedidos)} de {len(todos)} pedidos"
    headings=['PEDIDOS','VALOR DE ENVÍOS','PESO TOTAL','PRIORIDAD ALTA']
    totals=resumen(todos);visible=resumen(pedidos)
    foot=['Total listado',f'{len(pedidos)} pedidos','',visible[2],f'{visible[3]} altas',visible[1]]
    general=['Total general',f'{len(todos)} pedidos','',totals[2],f'{totals[3]} altas',totals[1]]
    ext=Path(path).suffix.lower()
    if ext=='.pdf':
        from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
        from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4,landscape
        styles=getSampleStyleSheet()
        normal=ParagraphStyle('Cell',fontName='Helvetica',fontSize=9,leading=13,textColor=colors.HexColor('#20252D'))
        white=ParagraphStyle('Header',parent=normal,fontName='Helvetica-Bold',textColor=colors.white)
        def para(value,style=normal):return Paragraph(escape(str(value)),style)
        story=[Paragraph('UPN CARGO S.A.C.',styles['Title']),Paragraph('Gestión de pedidos | Estado actual',styles['Heading2']),para(metadata),Spacer(1,15)]
        metrics=Table([[para(h,white) for h in headings],[para(v) for v in totals]],colWidths=[192]*4)
        metrics.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#171B21')),('BACKGROUND',(0,1),(-1,1),colors.HexColor('#FFF7DE')),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10),('LINEBELOW',(0,0),(-1,0),2,colors.HexColor('#FFB900'))]))
        story.extend([metrics,Spacer(1,18),para(scope),Spacer(1,10)])
        rows=[[para(h,white) for h in COLUMNS]]
        rows.extend([[para(v) for v in row] for row in filas(pedidos)])
        if not pedidos:rows.append([para('Sin resultados para el filtro aplicado.'),'','','','',''])
        rows.append([para(v) for v in foot])
        if filtro:rows.append([para(v) for v in general])
        table=Table(rows,colWidths=[85,235,125,95,100,128],repeatRows=1,hAlign='LEFT')
        commands=[('BACKGROUND',(0,0),(-1,0),colors.HexColor('#171B21')),('LINEBELOW',(0,0),(-1,0),2,colors.HexColor('#FFB900')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9),('LEFTPADDING',(0,0),(-1,-1),10),('RIGHTPADDING',(0,0),(-1,-1),10)]
        for i in range(1,1+len(pedidos)):
            commands.extend([('BACKGROUND',(0,i),(-1,i),colors.HexColor('#F4F6F9') if i%2==0 else colors.white),('LINEBELOW',(0,i),(-1,i),.4,colors.HexColor('#E4E7EB'))])
            value=pedidos[i-1]['Prioridad'];color={'Alta':'#FDE9E7','Media':'#FFF2C6','Baja':'#E1F4EB'}.get(value,'#FFFFFF');commands.append(('BACKGROUND',(4,i),(4,i),colors.HexColor(color)))
        start=len(rows)-(2 if filtro else 1)
        commands.extend([('BACKGROUND',(0,start),(-1,-1),colors.HexColor('#FFF7DE')),('LINEABOVE',(0,start),(-1,start),1.5,colors.HexColor('#FFB900'))])
        if not pedidos:commands.append(('SPAN',(0,1),(-1,1)))
        table.setStyle(TableStyle(commands));story.append(table)
        def footer(canvas,doc):
            canvas.setStrokeColor(colors.HexColor('#FFB900'));canvas.line(36,31,806,31);canvas.setFont('Helvetica',8);canvas.drawString(36,19,'SGIOL | Gestión de pedidos');canvas.drawRightString(806,19,f'Página {doc.page}')
        SimpleDocTemplate(str(path),pagesize=landscape(A4),rightMargin=36,leftMargin=36,topMargin=30,bottomMargin=44).build(story,onFirstPage=footer,onLaterPages=footer)
    elif ext=='.docx':
        from docx import Document
        from docx.shared import Inches,Pt,RGBColor
        from docx.enum.section import WD_ORIENT
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        doc=Document();section=doc.sections[0];section.orientation=WD_ORIENT.LANDSCAPE;section.page_width=Inches(11.7);section.page_height=Inches(8.3)
        section.left_margin=section.right_margin=Inches(.5)
        doc.styles['Normal'].font.name='Calibri';doc.styles['Normal'].font.size=Pt(10)
        doc.add_heading('UPN CARGO S.A.C.',0);doc.add_heading('Gestión de pedidos | Estado actual',1);doc.add_paragraph(metadata)
        def shade(cell,color):
            el=OxmlElement('w:shd');el.set(qn('w:fill'),color);cell._tc.get_or_add_tcPr().append(el)
        metrics=doc.add_table(rows=2,cols=4)
        for i,(h,v) in enumerate(zip(headings,totals)):
            metrics.cell(0,i).text=h;shade(metrics.cell(0,i),'171B21')
            for run in metrics.cell(0,i).paragraphs[0].runs:run.font.color.rgb=RGBColor(255,255,255);run.bold=True
            metrics.cell(1,i).text=v;shade(metrics.cell(1,i),'FFF7DE')
        doc.add_paragraph(scope)
        table=doc.add_table(rows=1,cols=6);table.style='Light Shading Accent 1'
        repeat=OxmlElement('w:tblHeader');table.rows[0]._tr.get_or_add_trPr().append(repeat)
        for cell,h in zip(table.rows[0].cells,COLUMNS):
            cell.text=h;shade(cell,'171B21')
            for run in cell.paragraphs[0].runs:run.font.color.rgb=RGBColor(255,255,255);run.bold=True
        for i,row in enumerate(filas(pedidos)):
            cells=table.add_row().cells
            for cell,value in zip(cells,row):cell.text=str(value);shade(cell,'F4F6F9' if i%2 else 'FFFFFF')
            shade(cells[4],{'Alta':'FDE9E7','Media':'FFF2C6','Baja':'E1F4EB'}.get(row[4],'FFFFFF'))
        if not pedidos:table.add_row().cells[0].text='Sin resultados para el filtro aplicado.'
        for row in ([foot,general] if filtro else [foot]):
            for cell,value in zip(table.add_row().cells,row):cell.text=str(value);shade(cell,'FFF7DE')
        section.footer.paragraphs[0].text='SGIOL | Gestión de pedidos'
        doc.save(path)
    else:raise ValueError('Seleccione PDF o DOCX.')
