from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView
from .models import ClaseSesion
from .forms import ClaseSesionForm

# CRUD clásico
class ClaseSesionListView(ListView):
    model = ClaseSesion
    template_name = 'clasesesion/clasesesion_list.html'
    context_object_name = 'sesiones'

class ClaseSesionCreateView(CreateView):
    model = ClaseSesion
    form_class = ClaseSesionForm
    template_name = 'clasesesion/clasesesion_form.html'
    success_url = reverse_lazy('clasesesion:sesion_list')

class ClaseSesionDeleteView(DeleteView):
    model = ClaseSesion
    template_name = 'clasesesion/clasesesion_confirm_delete.html'
    success_url = reverse_lazy('clasesesion:sesion_list')


# NUEVO: enviar listado por correo en PDF protegido
from django.core.mail import EmailMessage
from io import BytesIO
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PyPDF2 import PdfReader, PdfWriter
from django.conf import settings

def enviar_listado_clases(request):
    sesiones = ClaseSesion.objects.all()

    # Crear PDF temporal
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    y = 750
    p.setFont("Helvetica", 12)
    p.drawString(100, y, "Listado de Sesiones de Clase")
    y -= 40

    for s in sesiones:
        p.drawString(100, y, f"{s}")
        y -= 20
        if y < 50:
            p.showPage()
            y = 750

    p.save()

    # Encriptar PDF con contraseña 1234
    buffer.seek(0)
    reader = PdfReader(buffer)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.encrypt("1234")

    pdf_bytes = BytesIO()
    writer.write(pdf_bytes)
    pdf_bytes.seek(0)

    # Enviar por correo
    email = EmailMessage(
        subject="Listado de Sesiones de Clase",
        body="Adjunto el listado de sesiones de clase en PDF (contraseña: 1234).",
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[settings.DEFAULT_FROM_EMAIL],  # Cambiar a tu correo si quieres
    )
    email.attach("sesiones.pdf", pdf_bytes.read(), "application/pdf")
    email.send(fail_silently=False)

    return HttpResponse("Correo enviado correctamente con PDF protegido.")
