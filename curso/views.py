from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DetailView, DeleteView
from .models import Curso
from .forms import CursoForm

# Para enviar PDF por correo
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
import pdfkit
import tempfile
from PyPDF2 import PdfReader, PdfWriter
from datetime import datetime

class CursoListView(ListView):
    model = Curso
    template_name = 'curso/curso_list.html'
    context_object_name = 'cursos'

class CursoCreateView(CreateView):
    model = Curso
    form_class = CursoForm
    template_name = 'curso/curso_form.html'
    success_url = reverse_lazy('curso:list')

class CursoDetailView(DetailView):
    model = Curso
    template_name = 'curso/curso_detail.html'
    context_object_name = 'curso'

class CursoDeleteView(DeleteView):
    model = Curso
    template_name = 'curso/curso_confirm_delete.html'
    success_url = reverse_lazy('curso:list')


# ✉️ Enviar listado de cursos por correo en PDF protegido
from django.shortcuts import redirect
from django.contrib import messages

def enviar_listado_cursos(request):
    cursos = Curso.objects.all()

    # Renderizar HTML
    html = render_to_string('curso/cursos_listado_pdf.html', {
        'cursos': cursos,
        'fecha': datetime.now()
    })

    # Crear PDF temporal
    config = pdfkit.configuration(
        wkhtmltopdf=r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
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
        subject="Listado de Cursos",
        body="Se adjunta listado de cursos en PDF protegido.\nContraseña: 1234",
        to=["tu_correo@gmail.com"]
    )
    email.attach_file(encrypted_path)
    email.send()

    messages.success(request, "Listado de cursos enviado correctamente.")
    return redirect('curso:list')

