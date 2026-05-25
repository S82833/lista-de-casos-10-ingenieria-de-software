from datetime import date

from django.db.models import Q

from .models import Libro, Reserva


class ReglaReservaError(Exception):
    pass


class ControlReservas:

    @staticmethod
    def buscar_libro(termino: str = '', categoria: str = '') -> list[Libro]:
        qs = Libro.objects.all()
        if termino:
            qs = qs.filter(
                Q(titulo__icontains=termino)
                | Q(autor__icontains=termino)
                | Q(isbn__icontains=termino)
            )
        if categoria:
            qs = qs.filter(categoria__iexact=categoria)
        return list(qs.order_by('titulo'))

    @staticmethod
    def verificar_disponibilidad(id_libro: int) -> dict:
        libro = Libro.objects.get(pk=id_libro)
        return {
            'idLibro': libro.pk,
            'titulo': libro.titulo,
            'estado': libro.get_estado_disponibilidad_display(),
            'disponible': libro.disponible,
        }

    @staticmethod
    def validar_reglas_reserva(usuario, libro: Libro, fecha_recogida: date) -> None:
        if not libro.disponible and libro.estado_disponibilidad != Libro.Disponibilidad.RESERVADO:
            raise ReglaReservaError(
                f'El libro "{libro.titulo}" no está disponible para reserva.'
            )
        if fecha_recogida < date.today():
            raise ReglaReservaError('La fecha de recogida no puede ser en el pasado.')
        ya_existe = Reserva.objects.filter(
            usuario=usuario,
            libro=libro,
            estado__in=[Reserva.Estado.PENDIENTE, Reserva.Estado.APROBADA],
        ).exists()
        if ya_existe:
            raise ReglaReservaError(
                'Ya tienes una reserva activa para este libro.'
            )

    @classmethod
    def crear_reserva(cls, usuario, id_libro: int, fecha_recogida: date) -> Reserva:
        libro = Libro.objects.get(pk=id_libro)
        cls.validar_reglas_reserva(usuario, libro, fecha_recogida)
        reserva = Reserva(
            usuario=usuario,
            libro=libro,
            fecha_recogida=fecha_recogida,
        )
        reserva.crear_reserva()
        return reserva
