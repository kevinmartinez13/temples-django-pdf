from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView
from .models import Edificio
from .forms import EdificioForm

from django.http import HttpResponse
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from django.conf import settings
import io
from xhtml2pdf import pisa
from PyPDF2 import PdfReader, PdfWriter

# Vistas CRUD
class EdificioListView(ListView):
    model = Edificio
    template_name = 'edificio/edificio_list.html'
    context_object_name = 'edificios'

class EdificioCreateView(CreateView):
    model = Edificio
    form_class = EdificioForm
    template_name = 'edificio/edificio_form.html'
    success_url = reverse_lazy('edificio:listar')

class EdificioDeleteView(DeleteView):
    model = Edificio
    template_name = 'edificio/edificio_confirm_delete.html'
    success_url = reverse_lazy('edificio:listar')

# Enviar listado PDF por correo protegido
def enviar_listado_edificios(request):
    edificios = Edificio.objects.all()
    html = render_to_string('edificio/edificios_listado_pdf.html', {'edificios': edificios})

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
        subject="Listado de Edificios",
        body="Adjunto PDF con la lista de edificios (contraseña: 1234).",
        from_email=settings.EMAIL_HOST_USER,
        to=[settings.EMAIL_HOST_USER],
    )
    email.attach("Listado_Edificios.pdf", protected_pdf.read(), "application/pdf")
    email.send()

    return HttpResponse("Correo enviado con PDF protegido con contraseña 1234")

