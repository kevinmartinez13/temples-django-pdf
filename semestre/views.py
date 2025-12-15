from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView
from django.views import View
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from .models import Semestre
from .forms import SemestreForm
import io
from xhtml2pdf import pisa
from PyPDF2 import PdfReader, PdfWriter

class SemestreListView(ListView):
    model = Semestre
    template_name = 'semestre/semestre_list.html'
    context_object_name = 'semestres'

class SemestreCreateView(CreateView):
    model = Semestre
    form_class = SemestreForm
    template_name = 'semestre/semestre_form.html'
    success_url = reverse_lazy('semestre:listar')

class SemestreDeleteView(DeleteView):
    model = Semestre
    template_name = 'semestre/semestre_confirm_delete.html'
    success_url = reverse_lazy('semestre:listar')

class EnviarListadoSemestre(View):
    def get(self, request, *args, **kwargs):
        semestres = Semestre.objects.all()
        html = render_to_string('semestre/semestre_listado_pdf.html', {'semestres': semestres})
        
        # 1️⃣ Generar PDF con xhtml2pdf
        pdf_buffer = io.BytesIO()
        pisa_status = pisa.CreatePDF(io.BytesIO(html.encode('UTF-8')), dest=pdf_buffer)
        if pisa_status.err:
            return HttpResponse('Error al generar PDF', status=500)

        # 2️⃣ Proteger PDF con contraseña 1234
        pdf_buffer.seek(0)
        reader = PdfReader(pdf_buffer)
        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)
        writer.encrypt(user_password="1234")  # contraseña para abrir el PDF
        encrypted_pdf = io.BytesIO()
        writer.write(encrypted_pdf)
        encrypted_pdf.seek(0)

        # 3️⃣ Enviar por correo
        email = EmailMessage(
            'Listado de Semestres',
            'Adjunto el listado de semestres. La contraseña del PDF es 1234.',
            'kevinmartinezcl13@gmail.com',  # tu correo
            ['destinatario@example.com'],   # correo destino
        )
        email.attach('semestres.pdf', encrypted_pdf.read(), 'application/pdf')
        email.send()

        return HttpResponse('Listado enviado por correo correctamente.')


