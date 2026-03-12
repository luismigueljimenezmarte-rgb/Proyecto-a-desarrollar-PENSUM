from django import forms
from .models import Carrera, Asignatura


class CarreraForm(forms.ModelForm):
    class Meta:
        model = Carrera
        fields = [
            'nombre', 'nivel', 'modalidad', 'total_semestres',
            'recinto', 'duracion', 'fecha_pensum'
        ]


class AsignaturaForm(forms.ModelForm):
    class Meta:
        model = Asignatura
        fields = [
            'carrera', 'semestre', 'codigo', 'nombre', 'creditos', 'modalidad',
            'ht', 'hp', 'hi', 'ht_abs', 'hp_abs', 'hi_abs',
            'prerequisitos', 'componente_formacion'
        ]


class ImportarExcelForm(forms.Form):
    carrera = forms.ModelChoiceField(
        queryset=Carrera.objects.none(),
        label="Carrera"
    )
    archivo = forms.FileField(label="Archivo Excel (.xlsx o .xlsm)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['carrera'].queryset = Carrera.objects.all()