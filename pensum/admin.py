from django.contrib import admin
from .models import Carrera, Asignatura


@admin.register(Carrera)
class CarreraAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'nivel', 'modalidad', 'total_semestres', 'recinto', 'duracion')


@admin.register(Asignatura)
class AsignaturaAdmin(admin.ModelAdmin):
    list_display = (
        'codigo', 'nombre', 'carrera', 'semestre',
        'creditos', 'ht', 'hp', 'hi', 'ht_abs', 'hp_abs', 'hi_abs'
    )
    list_filter = ('semestre', 'carrera')