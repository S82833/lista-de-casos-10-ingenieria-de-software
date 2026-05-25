from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Inventario, Libro, Prestamo, Reporte, Reserva, Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ('username', 'nombre', 'correo', 'tipo', 'estado', 'is_staff')
    list_filter = ('tipo', 'estado', 'is_staff')
    search_fields = ('username', 'nombre', 'correo')
    fieldsets = UserAdmin.fieldsets + (
        ('Datos biblioteca', {
            'fields': (
                'nombre', 'correo', 'tipo', 'estado',
                'codigo_estudiante', 'carrera',
                'codigo_personal', 'departamento',
                'codigo_administrador', 'cargo',
            )
        }),
    )


@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    list_display = ('isbn', 'titulo', 'autor', 'categoria', 'estado_disponibilidad')
    list_filter = ('categoria', 'estado_disponibilidad')
    search_fields = ('titulo', 'autor', 'isbn')


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ('id', 'libro', 'usuario', 'fecha_reserva', 'fecha_recogida', 'estado')
    list_filter = ('estado',)
    search_fields = ('libro__titulo', 'usuario__nombre')


@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    list_display = ('id', 'libro', 'usuario', 'fecha_recojo', 'fecha_devolucion', 'estado_prestamo')
    list_filter = ('estado_prestamo',)


@admin.register(Inventario)
class InventarioAdmin(admin.ModelAdmin):
    list_display = ('libro', 'cantidad_total', 'cantidad_disponible')


@admin.register(Reporte)
class ReporteAdmin(admin.ModelAdmin):
    list_display = ('id', 'tipo_reporte', 'fecha_generacion', 'generado_por')
    list_filter = ('tipo_reporte',)
