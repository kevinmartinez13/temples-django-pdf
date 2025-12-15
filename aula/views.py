from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.http import HttpResponse
from .models import Aula
from xhtml2pdf import pisa
from datetime import datetime
import io
from PyPDF2 import PdfReader, PdfWriter


# 📋 LISTAR AULAS
def aula_list(request):
    aulas = Aula.objects.all()
    return render(request, 'aula/aula_list.html', {'aulas': aulas})


# ➕ CREAR AULA
def aula_create(request):
    if request.method == 'POST':
        Aula.objects.create(
            numero=request.POST['numero'],
            edificio_id=request.POST['edificio'],
            capacidad=request.POST['capacidad']
        )
        return redirect('aula:listar')

    return render(request, 'aula/aula_form.html')


# 🗑️ BORRAR AULA (SIN CORREO)
def aula_confirm_delete(request, pk):
    aula = get_object_or_404(Aula, pk=pk)

    if request.method == 'POST':
        aula.delete()
        return redirect('aula:listar')

    return render(request, 'aula/aula_confirm_delete.html', {'aula': aula})


# 📧 ENVIAR LISTADO POR CORREO (PDF ENCRIPTADO)
def enviar_listado_aulas(request):
    aulas = Aula.objects.all()

    html = render_to_string(
        'aula/aulas_listado_pdf.html',
        {'aulas': aulas, 'fecha': datetime.now()}
    )

    pdf_buffer = io.BytesIO()
    pisa.CreatePDF(io.StringIO(html), dest=pdf_buffer)

    pdf_buffer.seek(0)
    reader = PdfReader(pdf_buffer)
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    writer.encrypt("1234")

    encrypted_pdf = io.BytesIO()
    writer.write(encrypted_pdf)
    encrypted_pdf.seek(0)

    email = EmailMessage(
        subject='Listado de Aulas',
        body='Adjunto el listado de aulas. Contraseña: 1234',
        from_email='TU_CORREO@gmail.com',
        to=['TU_CORREO@gmail.com'],
    )

    email.attach(
        'listado_aulas.pdf',
        encrypted_pdf.read(),
        'application/pdf'
    )

    email.send()

    return HttpResponse("📧 Listado enviado correctamente")


