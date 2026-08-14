import io
import uuid
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Rect, String as DrawString

def generate_return_shipping_pdf(
    order_id: str,
    carrier: str = "Servientrega",
    customer_name: str = "Cliente C2M",
    customer_address: str = "Calle 100 # 15-20, Bogotá D.C.",
    workshop_name: str = "Taller Satélite Medellín"
) -> bytes:
    """
    Genera una etiqueta de devolución en formato PDF estandarizado para logística inversa en Colombia
    con código de seguimiento unificado y código de barras.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=16,
        leading=20,
        textColor=colors.HexColor('#1E293B'),
        fontName='Helvetica-Bold'
    )
    bold_style = ParagraphStyle(
        'DocBold',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        fontName='Helvetica-Bold'
    )
    norm_style = ParagraphStyle(
        'DocNorm',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        fontName='Helvetica'
    )

    tracking_code = f"COL-RET-{uuid.uuid4().hex[:8].upper()}"
    elements = []

    # Encabezado de la Guía
    elements.append(Paragraph("GUÍA DE DEVOLUCIÓN - LOGÍSTICA INVERSA COLOMBIA 🌿", title_style))
    elements.append(Spacer(1, 10))

    # Tabla de Datos Principales
    data_header = [
        [Paragraph("OPERADOR LOGÍSTICO:", bold_style), Paragraph(carrier.upper(), bold_style)],
        [Paragraph("CÓDIGO DE SEGUIMIENTO:", bold_style), Paragraph(tracking_code, bold_style)],
        [Paragraph("ID DE PEDIDO ASOCIADO:", norm_style), Paragraph(order_id, norm_style)]
    ]
    t_header = Table(data_header, colWidths=[180, 300])
    t_header.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))
    elements.append(t_header)
    elements.append(Spacer(1, 15))

    # Origen y Destino
    data_address = [
        [Paragraph("ORIGEN (RECOLECCIÓN CLIENTE)", bold_style), Paragraph("DESTINO (TALLER / BODEGA C2M)", bold_style)],
        [
            Paragraph(f"<b>Remitente:</b> {customer_name}<br/><b>Dirección:</b> {customer_address}<br/><b>Ciudad:</b> Bogotá D.C. / Colombia", norm_style),
            Paragraph(f"<b>Destinatario:</b> {workshop_name}<br/><b>Dirección:</b> Parque Industrial Satélite Lote 4<br/><b>Ciudad:</b> Medellín / Colombia", norm_style)
        ]
    ]
    t_address = Table(data_address, colWidths=[240, 240])
    t_address.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), colors.HexColor('#E0F2FE')),
        ('BACKGROUND', (1,0), (1,0), colors.HexColor('#FEF3C7')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#94A3B8')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('PADDING', (0,0), (-1,-1), 10),
    ]))
    elements.append(t_address)
    elements.append(Spacer(1, 20))

    # Código de Barras Simulado (Drawing)
    d = Drawing(480, 50)
    d.add(Rect(0, 0, 480, 45, fillColor=colors.HexColor('#0F172A'), strokeColor=None))
    d.add(DrawString(140, 16, f"|||||||| |||| ||||||| {tracking_code} |||||||| |||", fontSize=14, fillColor=colors.white, fontName='Helvetica-Bold'))
    elements.append(d)

    elements.append(Spacer(1, 10))
    elements.append(Paragraph("<b>Instrucciones:</b> Pegue esta etiqueta en el paquete original y entregue al mensajero autorizado de " + carrier + ".", norm_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
