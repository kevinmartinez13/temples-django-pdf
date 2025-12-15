from django.urls import path
from .views import EdificioListView, EdificioCreateView, EdificioDeleteView, enviar_listado_edificios

app_name = 'edificio'

urlpatterns = [
    path('', EdificioListView.as_view(), name='listar'),
    path('nuevo/', EdificioCreateView.as_view(), name='nuevo'),
    path('borrar/<int:pk>/', EdificioDeleteView.as_view(), name='borrar'),
    path('enviar-listado/', enviar_listado_edificios, name='enviar_listado'),
]

