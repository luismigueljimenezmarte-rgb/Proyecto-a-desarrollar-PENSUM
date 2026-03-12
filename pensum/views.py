from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponse
from openpyxl import load_workbook, Workbook
from .models import Carrera, Asignatura
from .forms import CarreraForm, AsignaturaForm, ImportarExcelForm

def inicio(request):
    carreras = Carrera.objects.all()
    return render(request, 'pensum/inicio.html', {'carreras': carreras})


def crear_carrera(request):
    if request.method == 'POST':
        form = CarreraForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('inicio')
    else:
        form = CarreraForm()
    return render(request, 'pensum/crear_carrera.html', {'form': form})


def crear_asignatura(request):
    if request.method == 'POST':
        form = AsignaturaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('inicio')
    else:
        form = AsignaturaForm()
    return render(request, 'pensum/crear_asignatura.html', {'form': form})


def detalle_carrera(request, carrera_id):
    carrera = get_object_or_404(Carrera, id=carrera_id)
    asignaturas = carrera.asignaturas.all().order_by('semestre', 'codigo')

    resumen_semestres = []
    for i in range(1, carrera.total_semestres + 1):
        materias = asignaturas.filter(semestre=i)

        total_creditos = sum(m.creditos for m in materias)
        total_ht = sum(m.ht for m in materias)
        total_hp = sum(m.hp for m in materias)
        total_hi = sum(m.hi for m in materias)
        total_ht_abs = sum(m.ht_abs for m in materias)
        total_hp_abs = sum(m.hp_abs for m in materias)
        total_hi_abs = sum(m.hi_abs for m in materias)
        total_horas = total_ht_abs + total_hp_abs + total_hi_abs

        resumen_semestres.append({
            'semestre': i,
            'materias': materias,
            'total_creditos': total_creditos,
            'total_ht': total_ht,
            'total_hp': total_hp,
            'total_hi': total_hi,
            'total_ht_abs': total_ht_abs,
            'total_hp_abs': total_hp_abs,
            'total_hi_abs': total_hi_abs,
            'total_horas': total_horas,
        })

    total_creditos_carrera = sum(a.creditos for a in asignaturas)
    total_ht_carrera = sum(a.ht for a in asignaturas)
    total_hp_carrera = sum(a.hp for a in asignaturas)
    total_hi_carrera = sum(a.hi for a in asignaturas)
    total_ht_abs_carrera = sum(a.ht_abs for a in asignaturas)
    total_hp_abs_carrera = sum(a.hp_abs for a in asignaturas)
    total_hi_abs_carrera = sum(a.hi_abs for a in asignaturas)
    total_horas_carrera = total_ht_abs_carrera + total_hp_abs_carrera + total_hi_abs_carrera

    contexto = {
        'carrera': carrera,
        'asignaturas': asignaturas,
        'resumen_semestres': resumen_semestres,
        'total_creditos_carrera': total_creditos_carrera,
        'total_ht_carrera': total_ht_carrera,
        'total_hp_carrera': total_hp_carrera,
        'total_hi_carrera': total_hi_carrera,
        'total_ht_abs_carrera': total_ht_abs_carrera,
        'total_hp_abs_carrera': total_hp_abs_carrera,
        'total_hi_abs_carrera': total_hi_abs_carrera,
        'total_horas_carrera': total_horas_carrera,
    }

    return render(request, 'pensum/detalle_carrera.html', contexto)

def importar_excel(request):
    if request.method == 'POST':
        form = ImportarExcelForm(request.POST, request.FILES)
        if form.is_valid():
            carrera = form.cleaned_data['carrera']
            archivo = form.cleaned_data['archivo']

            try:
                wb = load_workbook(archivo, keep_vba=True, data_only=False)

                if 'PÉNSUM' not in wb.sheetnames:
                    messages.error(request, 'El archivo no contiene la hoja PÉNSUM.')
                    return redirect('importar_excel')

                ws = wb['PÉNSUM']

                # Encabezado
                nombre_carrera_excel = ws['B2'].value
                recinto = ws['B3'].value
                duracion = ws['E3'].value
                fecha = ws['K4'].value

                if nombre_carrera_excel:
                    carrera.nombre = str(nombre_carrera_excel).strip()
                if recinto:
                    carrera.recinto = str(recinto).strip()
                if duracion:
                    try:
                        carrera.duracion = int(duracion)
                    except:
                        pass
                if fecha:
                    try:
                        carrera.fecha_pensum = fecha
                    except:
                        pass
                carrera.save()

                # Borrar asignaturas viejas de esa carrera antes de volver a importar
                carrera.asignaturas.all().delete()

                periodo_actual = None
                filas_importadas = 0

                for fila in range(8, ws.max_row + 1):
                    col_a = ws[f'A{fila}'].value
                    col_b = ws[f'B{fila}'].value
                    col_c = ws[f'C{fila}'].value
                    col_d = ws[f'D{fila}'].value
                    col_e = ws[f'E{fila}'].value
                    col_f = ws[f'F{fila}'].value
                    col_g = ws[f'G{fila}'].value
                    col_h = ws[f'H{fila}'].value
                    col_i = ws[f'I{fila}'].value
                    col_j = ws[f'J{fila}'].value
                    col_k = ws[f'K{fila}'].value

                    # detectar periodo
                    if col_b and isinstance(col_b, str) and col_b.strip().upper().startswith('PERIODO'):
                        texto = col_b.strip().upper().replace('PERIODO', '').strip()
                        try:
                            periodo_actual = int(texto)
                        except:
                            periodo_actual = None
                        continue

                    # si no hay código o no hay nombre, saltar
                    if not col_a or not col_b:
                        continue

                    # si no hay período todavía, saltar
                    if not periodo_actual:
                        continue

                    # si créditos no es número, saltar
                    try:
                        creditos = int(col_i or 0)
                    except:
                        continue

                    asignatura = Asignatura(
                        carrera=carrera,
                        semestre=periodo_actual,
                        codigo=str(col_a).strip(),
                        nombre=str(col_b).strip(),
                        creditos=creditos,
                        modalidad=carrera.modalidad,
                        ht=int(col_c or 0),
                        hp=int(col_d or 0),
                        hi=int(col_e or 0),
                        ht_abs=int(col_f or 0),
                        hp_abs=int(col_g or 0),
                        hi_abs=int(col_h or 0),
                        prerequisitos=str(col_j).strip() if col_j else '',
                        componente_formacion=str(col_k).strip() if col_k else '',
                    )

                    asignatura.full_clean()
                    asignatura.save()
                    filas_importadas += 1

                messages.success(request, f'Se importaron {filas_importadas} asignaturas desde la plantilla oficial.')
                return redirect('detalle_carrera', carrera_id=carrera.id)

            except Exception as e:
                messages.error(request, f'Error al importar la plantilla oficial: {e}')
                return redirect('importar_excel')
    else:
        form = ImportarExcelForm()

    return render(request, 'pensum/importar_excel.html', {'form': form})

def descargar_plantilla_excel(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "Plantilla Pensum"

    encabezados = [
        'semestre', 'codigo', 'nombre', 'creditos',
        'modalidad', 'ht', 'hp', 'hiv', 'hpv', 'hi'
    ]
    ws.append(encabezados)

    ws.append([1, 'INF-101', 'Introducción a la Informática', 3, 'semipresencial', 15, 15, 15, 0, 0])
    ws.append([1, 'MAT-101', 'Matemática Básica', 4, 'presencial', 30, 30, 0, 0, 0])
    ws.append([2, 'INV-201', 'Metodología de la Investigación', 2, 'virtual', 0, 0, 15, 0, 15])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=plantilla_pensum.xlsx'

    wb.save(response)
    return response

def editar_asignatura(request, asignatura_id):
    asignatura = get_object_or_404(Asignatura, id=asignatura_id)

    if request.method == 'POST':
        form = AsignaturaForm(request.POST, instance=asignatura)
        if form.is_valid():
            form.save()
            messages.success(request, 'Asignatura actualizada correctamente.')
            return redirect('detalle_carrera', carrera_id=asignatura.carrera.id)
    else:
        form = AsignaturaForm(instance=asignatura)

    return render(request, 'pensum/editar_asignatura.html', {'form': form, 'asignatura': asignatura})


def eliminar_asignatura(request, asignatura_id):
    asignatura = get_object_or_404(Asignatura, id=asignatura_id)
    carrera_id = asignatura.carrera.id

    if request.method == 'POST':
        asignatura.delete()
        messages.success(request, 'Asignatura eliminada correctamente.')
        return redirect('detalle_carrera', carrera_id=carrera_id)

    return render(request, 'pensum/eliminar_asignatura.html', {'asignatura': asignatura})