from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView, DetailView, View
from django.template.loader import render_to_string
from django.http import HttpResponse
from django.core.mail import EmailMessage
import pdfkit
import tempfile
from PyPDF2 import PdfReader, PdfWriter

from .models import Calificacion
from .forms import CalificacionForm

class CalificacionListView(ListView):
    model = Calificacion
    template_name = 'calificacion/calificacion_list.html'
    context_object_name = 'calificaciones'

class CalificacionCreateView(CreateView):
    model = Calificacion
    form_class = CalificacionForm
    template_name = 'calificacion/calificacion_form.html'
    success_url = reverse_lazy('calificacion:list')

class CalificacionDetailView(DetailView):
    model = Calificacion
    template_name = 'calificacion/calificacion_detail.html'
    context_object_name = 'calificacion'

class CalificacionDeleteView(DeleteView):
    model = Calificacion
    template_name = 'calificacion/calificacion_confirm_delete.html'
    success_url = reverse_lazy('calificacion:list')

# ✅ Vista para enviar listado por correo en PDF encriptado
class EnviarListadoCalificacionesView(View):
    def get(self, request, *args, **kwargs):
        calificaciones = Calificacion.objects.all()

        # Renderizar HTML del listado
        html = render_to_string('calificacion/calificaciones_listado_pdf.html', {
            'calificaciones': calificaciones
        })

        # Crear PDF temporal
        config = pdfkit.configuration(
            wkhtmltopdf=r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"  # Ajusta la ruta si es diferente
        )

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_pdf:
            pdfkit.from_string(html, tmp_pdf.name, configuration=config)

            # Encriptar PDF
            reader = PdfReader(tmp_pdf.name)
            writer = PdfWriter()
            for page in reader.pages:
                writer.add_page(page)

            writer.encrypt("1234")
            encrypted_path = tmp_pdf.name.replace(".pdf", "_seguro.pdf")
            with open(encrypted_path, "wb") as f:
                writer.write(f)

        # Enviar correo
        email = EmailMessage(
            subject="Listado de Calificaciones",
            body="Se adjunta listado de calificaciones.\nContraseña para abrir: 1234",
            to=["tu_correo@gmail.com"]  # Cambia por tu correo
        )
        email.attach_file(encrypted_path)
        email.send()

        return HttpResponse("Listado enviado correctamente por correo.")

