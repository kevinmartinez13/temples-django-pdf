from django.urls import path
from .views import ProfesorListView, ProfesorCreateView, ProfesorDeleteView, EnviarListadoProfesor

app_name = 'profesor'

urlpatterns = [
    path('', ProfesorListView.as_view(), name='listar'),
    path('nuevo/', ProfesorCreateView.as_view(), name='nuevo'),
    path('borrar/<int:pk>/', ProfesorDeleteView.as_view(), name='borrar'),
    path('enviar-listado/', EnviarListadoProfesor.as_view(), name='enviar_listado'),
]



