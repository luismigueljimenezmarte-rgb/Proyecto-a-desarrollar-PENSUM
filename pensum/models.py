from django.db import models
from django.core.exceptions import ValidationError


class Carrera(models.Model):
    MODALIDADES = [
        ('presencial', 'Presencial'),
        ('semipresencial', 'Semipresencial'),
        ('virtual', 'Virtual'),
    ]

    NIVELES = [
        ('tecnico', 'Técnico'),
        ('grado', 'Grado'),
        ('postgrado', 'Postgrado'),
    ]

    nombre = models.CharField(max_length=150)
    nivel = models.CharField(max_length=20, choices=NIVELES)
    modalidad = models.CharField(max_length=20, choices=MODALIDADES)
    total_semestres = models.PositiveIntegerField()

    recinto = models.CharField(max_length=150, blank=True, null=True)
    duracion = models.PositiveIntegerField(blank=True, null=True)
    fecha_pensum = models.DateField(blank=True, null=True)

    def __str__(self):
        return self.nombre

    @property
    def total_creditos(self):
        return sum(a.creditos for a in self.asignaturas.all())

    @property
    def total_horas(self):
        return sum(a.total_horas for a in self.asignaturas.all())

    @property
    def limites_creditos(self):
        limites = {
            'tecnico': (60, 90),
            'grado': (120, 260),
            'postgrado': (20, 60),
        }
        return limites.get(self.nivel, (0, 9999))

    @property
    def estado_limite_creditos(self):
        minimo, maximo = self.limites_creditos
        total = self.total_creditos

        if total < minimo:
            return f"Por debajo del mínimo ({minimo})"
        elif total > maximo:
            return f"Por encima del máximo ({maximo})"
        return "Cumple"


class Asignatura(models.Model):
    MODALIDADES = [
        ('presencial', 'Presencial'),
        ('semipresencial', 'Semipresencial'),
        ('virtual', 'Virtual'),
    ]

    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='asignaturas')
    semestre = models.PositiveIntegerField()
    codigo = models.CharField(max_length=20)
    nombre = models.CharField(max_length=200)
    creditos = models.PositiveIntegerField()
    modalidad = models.CharField(max_length=20, choices=MODALIDADES)

    ht = models.PositiveIntegerField(default=0)   # semanal
    hp = models.PositiveIntegerField(default=0)   # semanal
    hi = models.PositiveIntegerField(default=0)   # semanal

    ht_abs = models.PositiveIntegerField(default=0)
    hp_abs = models.PositiveIntegerField(default=0)
    hi_abs = models.PositiveIntegerField(default=0)

    prerequisitos = models.CharField(max_length=255, blank=True, null=True)
    componente_formacion = models.CharField(max_length=150, blank=True, null=True)

    @property
    def hiv(self):
        return 0

    @property
    def hpv(self):
        return 0

    @property
    def total_horas(self):
        return self.ht_abs + self.hp_abs + self.hi_abs

    @property
    def horas_referencia(self):
        return self.creditos * 15

    @property
    def estado_validacion(self):
        if self.total_horas <= 0:
            return "Inválida"
        return "Correcta"

    def clean(self):
        if self.total_horas <= 0:
            raise ValidationError("La asignatura debe tener horas absolutas mayores que cero.")

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"