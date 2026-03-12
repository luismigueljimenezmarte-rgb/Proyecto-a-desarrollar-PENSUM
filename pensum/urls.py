from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('crear-carrera/', views.crear_carrera, name='crear_carrera'),
    path('crear-asignatura/', views.crear_asignatura, name='crear_asignatura'),
    path('importar-excel/', views.importar_excel, name='importar_excel'),
    path('carrera/<int:carrera_id>/', views.detalle_carrera, name='detalle_carrera'),
    path('descargar-plantilla-excel/', views.descargar_plantilla_excel, name='descargar_plantilla_excel'),
    path('asignatura/<int:asignatura_id>/editar/', views.editar_asignatura, name='editar_asignatura'),
    path('asignatura/<int:asignatura_id>/eliminar/', views.eliminar_asignatura, name='eliminar_asignatura'),
]