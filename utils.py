from fpdf import FPDF
from datetime import datetime

def generate_invoice_pdf(venta, detalles):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Título
    pdf.cell(200, 10, txt="FACTURA DE VENTA", ln=1, align="C")
    pdf.ln(10)
    
    # Información de la venta
    pdf.cell(200, 10, txt=f"Venta #: {venta.id}", ln=1)
    pdf.cell(200, 10, txt=f"Fecha: {venta.fecha_venta.strftime('%d/%m/%Y %H:%M')}", ln=1)
    pdf.cell(200, 10, txt=f"Cajero: {venta.cajero.usuario}", ln=1)
    pdf.ln(10)
    
    # Encabezados de la tabla
    pdf.cell(40, 10, txt="Producto", border=1)
    pdf.cell(20, 10, txt="Cantidad", border=1)
    pdf.cell(30, 10, txt="Precio Unit.", border=1)
    pdf.cell(30, 10, txt="Subtotal", border=1, ln=1)
    
    # Detalles de productos
    total = 0
    for detalle in detalles:
        subtotal = detalle.cantidad * detalle.precio_unitario
        total += subtotal
        
        pdf.cell(40, 10, txt=detalle.descripcion[:30], border=1)
        pdf.cell(20, 10, txt=str(detalle.cantidad), border=1)
        pdf.cell(30, 10, txt=f"${detalle.precio_unitario:.2f}", border=1)
        pdf.cell(30, 10, txt=f"${subtotal:.2f}", border=1, ln=1)
    
    # Total
    pdf.ln(5)
    pdf.cell(90, 10, txt="", border=0)
    pdf.cell(30, 10, txt="TOTAL:", border=1)
    pdf.cell(30, 10, txt=f"${total:.2f}", border=1, ln=1)
    
    return pdf.output(dest="S").encode("latin1")
