from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView
from django.views import View
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from .models import Departamento
from .forms import DepartamentoForm
import io
from xhtml2pdf import pisa

class DepartamentoListView(ListView):
    model = Departamento
    template_name = 'departamento/departamento_list.html'
    context_object_name = 'departamentos'

class DepartamentoCreateView(CreateView):
    model = Departamento
    form_class = DepartamentoForm
    template_name = 'departamento/departamento_form.html'
    success_url = reverse_lazy('departamento:listar')

class DepartamentoDeleteView(DeleteView):
    model = Departamento
    template_name = 'departamento/departamento_confirm_delete.html'
    success_url = reverse_lazy('departamento:listar')

class EnviarListadoDepartamento(View):
    def get(self, request, *args, **kwargs):
        departamentos = Departamento.objects.all()
        html = render_to_string('departamento/departamento_listado_pdf.html', {'departamentos': departamentos})
        result = io.BytesIO()
        pisa_status = pisa.CreatePDF(io.BytesIO(html.encode('UTF-8')), dest=result)
        if pisa_status.err:
            return HttpResponse('Error al generar PDF', status=500)

        # Enviar por correo
        email = EmailMessage(
            'Listado de Departamentos',
            'Adjunto el listado de departamentos.',
            'tu_correo@example.com',  # reemplaza con tu correo
            ['destinatario@example.com'],  # reemplaza con el correo destino
        )
        email.attach('departamentos.pdf', result.getvalue(), 'application/pdf')
        email.send()

        return HttpResponse('Listado enviado por correo correctamente.')

