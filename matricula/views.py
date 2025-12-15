from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView
from .models import Matricula
from .forms import MatriculaForm

from django.http import HttpResponse
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from django.conf import settings
import io
from xhtml2pdf import pisa
from PyPDF2 import PdfReader, PdfWriter

# Vistas CRUD
class MatriculaListView(ListView):
    model = Matricula
    template_name = 'matricula/matricula_list.html'
    context_object_name = 'matriculas'

class MatriculaCreateView(CreateView):
    model = Matricula
    form_class = MatriculaForm
    template_name = 'matricula/matricula_form.html'
    success_url = reverse_lazy('matricula:listar')

class MatriculaDeleteView(DeleteView):
    model = Matricula
    template_name = 'matricula/matricula_confirm_delete.html'
    success_url = reverse_lazy('matricula:listar')

# Enviar listado PDF por correo protegido
def enviar_listado_matriculas(request):
    matriculas = Matricula.objects.all()
    html = render_to_string('matricula/matriculas_listado_pdf.html', {'matriculas': matriculas})

    # Generar PDF
    pdf_buffer = io.BytesIO()
    pisa_status = pisa.CreatePDF(io.BytesIO(html.encode('UTF-8')), dest=pdf_buffer)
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
        subject="Listado de Matrículas",
        body="Adjunto PDF con la lista de matrículas (contraseña: 1234).",
        from_email=settings.EMAIL_HOST_USER,
        to=[settings.EMAIL_HOST_USER],  # Cambiar al correo de destino si quieres
    )
    email.attach("Listado_Matriculas.pdf", protected_pdf.read(), "application/pdf")
    email.send()

    return HttpResponse("Correo enviado con PDF protegido con contraseña 1234")


