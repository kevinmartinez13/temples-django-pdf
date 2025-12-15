from django.urls import path
from .views import (
    CursoListView, CursoCreateView, CursoDetailView, CursoDeleteView,
    enviar_listado_cursos
)

app_name = 'curso'

urlpatterns = [
    path('', CursoListView.as_view(), name='list'),
    path('nuevo/', CursoCreateView.as_view(), name='create'),
    path('<int:pk>/', CursoDetailView.as_view(), name='detail'),
    path('<int:pk>/borrar/', CursoDeleteView.as_view(), name='delete'),
    path('enviar-listado/', enviar_listado_cursos, name='enviar_listado'),
]

