from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView
from .models import Estudiante
from .forms import EstudianteForm

from django.http import HttpResponse
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from django.conf import settings
import io
from xhtml2pdf import pisa
from PyPDF2 import PdfReader, PdfWriter

# CRUD
class EstudianteListView(ListView):
    model = Estudiante
    template_name = 'estudiante/estudiante_list.html'
    context_object_name = 'estudiantes'

class EstudianteCreateView(CreateView):
    model = Estudiante
    form_class = EstudianteForm
    template_name = 'estudiante/estudiante_form.html'
    success_url = reverse_lazy('estudiante:listar')

class EstudianteDeleteView(DeleteView):
    model = Estudiante
    template_name = 'estudiante/estudiante_confirm_delete.html'
    success_url = reverse_lazy('estudiante:listar')


# Enviar listado PDF por correo protegido con contraseña 1234
def enviar_listado_estudiantes(request):
    estudiantes = Estudiante.objects.all()
    html = render_to_string('estudiante/estudiantes_listado_pdf.html', {'estudiantes': estudiantes})

    # Generar PDF
    pdf_buffer = io.BytesIO()
    pisa_status = pisa.CreatePDF(io.StringIO(html), dest=pdf_buffer)
    if pisa_status.err:
        return HttpResponse('Error al generar PDF', status=500)

    pdf_buffer.seek(0)
    reader = PdfReader(pdf_buffer)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.encrypt("1234")  # contraseña del PDF

    protected_pdf = io.BytesIO()
    writer.write(protected_pdf)
    protected_pdf.seek(0)

    # Enviar correo
    email = EmailMessage(
        subject="Listado de Estudiantes",
        body="Adjunto PDF con la lista de estudiantes (contraseña: 1234).",
        from_email=settings.EMAIL_HOST_USER,
        to=[settings.EMAIL_HOST_USER],  # Puedes cambiar al destinatario deseado
    )
    email.attach("Listado_Estudiantes.pdf", protected_pdf.read(), "application/pdf")
    email.send()

    return HttpResponse("Correo enviado con PDF protegido con contraseña 1234")

