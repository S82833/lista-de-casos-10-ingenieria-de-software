from collections import Counter

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BuscarLibroForm, LibroForm, LoginForm, ReservaForm
from .models import Libro, Prestamo, Reporte, Reserva, Usuario
from .services import ControlReservas, ReglaReservaError


def login_view(request):
    if request.user.is_authenticated:
        return redirect('biblioteca:buscar_libro')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenido, {user.nombre or user.username}.')
            if user.es_administrador:
                return redirect('biblioteca:admin_panel')
            return redirect('biblioteca:buscar_libro')
    else:
        form = LoginForm(request)
    return render(request, 'biblioteca/login.html', {'form': form})


@login_required(login_url='biblioteca:login')
def logout_view(request):
    logout(request)
    messages.info(request, 'Has cerrado sesión.')
    return redirect('biblioteca:login')


@login_required(login_url='biblioteca:login')
def buscar_libro(request):
    form = BuscarLibroForm(request.GET or None)
    termino = ''
    categoria = ''
    if form.is_valid():
        termino = form.cleaned_data.get('termino', '')
        categoria = form.cleaned_data.get('categoria', '')
    libros = ControlReservas.buscar_libro(termino=termino, categoria=categoria)
    return render(request, 'biblioteca/buscar_libro.html', {
        'form': form,
        'libros': libros,
        'total': len(libros),
    })


@login_required(login_url='biblioteca:login')
def detalle_libro(request, id_libro: int):
    libro = get_object_or_404(Libro, pk=id_libro)
    info = ControlReservas.verificar_disponibilidad(id_libro)
    return render(request, 'biblioteca/detalle_libro.html', {
        'libro': libro,
        'info': info,
    })


@login_required(login_url='biblioteca:login')
def reservar_libro(request, id_libro: int):
    libro = get_object_or_404(Libro, pk=id_libro)
    if request.method == 'POST':
        form = ReservaForm(request.POST)
        if form.is_valid():
            try:
                reserva = ControlReservas.crear_reserva(
                    usuario=request.user,
                    id_libro=libro.pk,
                    fecha_recogida=form.cleaned_data['fecha_recogida'],
                )
            except ReglaReservaError as exc:
                messages.error(request, str(exc))
            else:
                messages.success(
                    request,
                    f'Reserva creada para "{reserva.libro.titulo}". '
                    f'Recoge el {reserva.fecha_recogida:%d/%m/%Y}.',
                )
                return redirect('biblioteca:mis_reservas')
    else:
        form = ReservaForm()
    return render(request, 'biblioteca/reservar_libro.html', {
        'libro': libro,
        'form': form,
    })


@login_required(login_url='biblioteca:login')
def mis_reservas(request):
    reservas = Reserva.objects.filter(usuario=request.user).select_related('libro')
    return render(request, 'biblioteca/mis_reservas.html', {'reservas': reservas})


@login_required(login_url='biblioteca:login')
@require_POST
def cancelar_reserva(request, id_reserva: int):
    reserva = get_object_or_404(Reserva, pk=id_reserva, usuario=request.user)
    if reserva.estado in (Reserva.Estado.CANCELADA, Reserva.Estado.COMPLETADA,
                          Reserva.Estado.RECHAZADA):
        messages.warning(request, 'Esta reserva ya no se puede cancelar.')
    else:
        reserva.cancelar()
        messages.success(request, f'Reserva #{reserva.pk} cancelada.')
    return redirect('biblioteca:mis_reservas')


@login_required(login_url='biblioteca:login')
def historial(request):
    reservas = Reserva.objects.filter(usuario=request.user).select_related('libro')
    prestamos = Prestamo.objects.filter(usuario=request.user).select_related('libro')
    return render(request, 'biblioteca/historial.html', {
        'reservas': reservas,
        'prestamos': prestamos,
    })


def _es_admin(user) -> bool:
    if not user.is_authenticated:
        return False
    if hasattr(user, 'es_administrador'):
        return bool(user.es_administrador)
    return user.is_staff


admin_required = user_passes_test(_es_admin, login_url='biblioteca:login')


@login_required(login_url='biblioteca:login')
@admin_required
def admin_panel(request):
    stats = {
        'total_libros': Libro.objects.count(),
        'reservas_pendientes': Reserva.objects.filter(estado=Reserva.Estado.PENDIENTE).count(),
        'reservas_aprobadas': Reserva.objects.filter(estado=Reserva.Estado.APROBADA).count(),
        'usuarios_activos': Usuario.objects.filter(estado=Usuario.Estado.ACTIVO).count(),
    }
    return render(request, 'biblioteca/admin_panel.html', {'stats': stats})


@login_required(login_url='biblioteca:login')
@admin_required
def inventario(request):
    libros = Libro.objects.all().order_by('titulo')
    return render(request, 'biblioteca/inventario.html', {'libros': libros})


@login_required(login_url='biblioteca:login')
@admin_required
def agregar_libro(request):
    if request.method == 'POST':
        form = LibroForm(request.POST)
        if form.is_valid():
            libro = form.save()
            messages.success(request, f'Libro "{libro.titulo}" agregado.')
            return redirect('biblioteca:inventario')
    else:
        form = LibroForm()
    return render(request, 'biblioteca/libro_form.html', {
        'form': form,
        'titulo_pagina': 'Agregar libro',
    })


@login_required(login_url='biblioteca:login')
@admin_required
def editar_libro(request, id_libro: int):
    libro = get_object_or_404(Libro, pk=id_libro)
    if request.method == 'POST':
        form = LibroForm(request.POST, instance=libro)
        if form.is_valid():
            form.save()
            messages.success(request, f'Libro "{libro.titulo}" actualizado.')
            return redirect('biblioteca:inventario')
    else:
        form = LibroForm(instance=libro)
    return render(request, 'biblioteca/libro_form.html', {
        'form': form,
        'libro': libro,
        'titulo_pagina': 'Editar libro',
    })


@login_required(login_url='biblioteca:login')
@admin_required
@require_POST
def eliminar_libro(request, id_libro: int):
    libro = get_object_or_404(Libro, pk=id_libro)
    titulo = libro.titulo
    libro.delete()
    messages.success(request, f'Libro "{titulo}" eliminado.')
    return redirect('biblioteca:inventario')


@login_required(login_url='biblioteca:login')
@admin_required
def gestionar_reservas(request):
    reservas = (
        Reserva.objects.select_related('libro', 'usuario')
        .order_by('-fecha_reserva')
    )
    return render(request, 'biblioteca/gestionar_reservas.html', {
        'reservas': reservas,
    })


@login_required(login_url='biblioteca:login')
@admin_required
@require_POST
def aprobar_reserva(request, id_reserva: int):
    reserva = get_object_or_404(Reserva, pk=id_reserva)
    if reserva.estado != Reserva.Estado.PENDIENTE:
        messages.warning(request, 'Solo se pueden aprobar reservas pendientes.')
    else:
        reserva.estado = Reserva.Estado.APROBADA
        reserva.save(update_fields=['estado'])
        messages.success(request, f'Reserva #{reserva.pk} aprobada.')
    return redirect('biblioteca:gestionar_reservas')


@login_required(login_url='biblioteca:login')
@admin_required
@require_POST
def rechazar_reserva(request, id_reserva: int):
    reserva = get_object_or_404(Reserva, pk=id_reserva)
    if reserva.estado != Reserva.Estado.PENDIENTE:
        messages.warning(request, 'Solo se pueden rechazar reservas pendientes.')
    else:
        reserva.estado = Reserva.Estado.RECHAZADA
        reserva.save(update_fields=['estado'])
        if not Reserva.objects.filter(
            libro=reserva.libro,
            estado__in=[Reserva.Estado.PENDIENTE, Reserva.Estado.APROBADA],
        ).exclude(pk=reserva.pk).exists():
            reserva.libro.estado_disponibilidad = Libro.Disponibilidad.DISPONIBLE
            reserva.libro.save(update_fields=['estado_disponibilidad'])
        messages.success(request, f'Reserva #{reserva.pk} rechazada.')
    return redirect('biblioteca:gestionar_reservas')


@login_required(login_url='biblioteca:login')
@admin_required
def reportes(request):
    tipo = request.GET.get('tipo')
    contenido = None
    titulo = None

    if tipo == Reporte.Tipo.LIBROS_MAS_PRESTADOS:
        data = (
            Libro.objects.annotate(n=Count('prestamos'))
            .order_by('-n')[:10]
        )
        contenido = [(l.titulo, l.autor, l.n) for l in data]
        titulo = 'Libros más prestados'
    elif tipo == Reporte.Tipo.RESERVAS_POR_MES:
        counter = Counter()
        for r in Reserva.objects.all():
            counter[r.fecha_reserva.strftime('%Y-%m')] += 1
        contenido = sorted(counter.items())
        titulo = 'Reservas por mes'
    elif tipo == Reporte.Tipo.USUARIOS_ACTIVOS:
        data = (
            Usuario.objects.annotate(n=Count('reservas'))
            .filter(estado=Usuario.Estado.ACTIVO)
            .order_by('-n')[:20]
        )
        contenido = [(u.nombre, u.get_tipo_display(), u.n) for u in data]
        titulo = 'Usuarios activos'
    elif tipo == Reporte.Tipo.INVENTARIO_GENERAL:
        contenido = []
        for l in Libro.objects.all():
            contenido.append((l.isbn, l.titulo, l.categoria,
                              l.get_estado_disponibilidad_display()))
        titulo = 'Inventario general'

    if tipo and contenido is not None:
        Reporte.objects.create(
            tipo_reporte=tipo,
            generado_por=request.user,
            contenido={'titulo': titulo, 'filas': contenido},
        )

    return render(request, 'biblioteca/reportes.html', {
        'tipo': tipo,
        'titulo': titulo,
        'contenido': contenido,
        'opciones': Reporte.Tipo.choices,
        'reportes_recientes': Reporte.objects.all()[:5],
    })
