from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from biblioteca.models import (
    Inventario, Libro, Prestamo, Reserva, Usuario,
)


LIBROS = [
    ('978-3-16-148410-0', 'El principito', 'Antoine de Saint-Exupéry', 'Ficción', 'Reynal & Hitchcock', 1943),
    ('978-0-06-112008-4', 'Cien años de soledad', 'Gabriel García Márquez', 'Ficción', 'Sudamericana', 1967),
    ('978-0-452-28423-4', '1984', 'George Orwell', 'Ciencia Ficción', 'Secker & Warburg', 1949),
    ('978-84-376-0494-7', 'Don Quijote de la Mancha', 'Miguel de Cervantes', 'Clásicos', 'Francisco de Robles', 1605),
    ('978-958-04-9512-3', 'Crónica de una muerte anunciada', 'Gabriel García Márquez', 'Ficción', 'La Oveja Negra', 1981),
    ('978-84-204-8203-6', 'La sombra del viento', 'Carlos Ruiz Zafón', 'Misterio', 'Planeta', 2001),
    ('978-0-7432-7356-5', 'El código Da Vinci', 'Dan Brown', 'Suspenso', 'Doubleday', 2003),
    ('978-0-7432-4722-1', 'Harry Potter y la piedra filosofal', 'J. K. Rowling', 'Fantasía', 'Bloomsbury', 1997),
    ('978-0-13-468599-1', 'Clean Code', 'Robert C. Martin', 'Tecnología', 'Prentice Hall', 2008),
    ('978-0-201-63361-0', 'Design Patterns', 'Erich Gamma et al.', 'Tecnología', 'Addison-Wesley', 1994),
    ('978-84-339-0824-3', 'Rayuela', 'Julio Cortázar', 'Ficción', 'Sudamericana', 1963),
    ('978-84-322-0832-6', 'La casa de los espíritus', 'Isabel Allende', 'Ficción', 'Plaza & Janés', 1982),
]


USUARIOS_DEMO = [
    {
        'username': 'estudiante1', 'nombre': 'Daira Solis',
        'correo': 'daira@biblioteca.edu', 'tipo': Usuario.Tipo.ESTUDIANTE,
        'codigo_estudiante': 'U20231001', 'carrera': 'Ing. de Software',
    },
    {
        'username': 'estudiante2', 'nombre': 'Mauricio Roldan',
        'correo': 'mauricio@biblioteca.edu', 'tipo': Usuario.Tipo.ESTUDIANTE,
        'codigo_estudiante': 'U20231002', 'carrera': 'Ing. de Sistemas',
    },
    {
        'username': 'profesor1', 'nombre': 'Crystell Castro',
        'correo': 'crystell@biblioteca.edu', 'tipo': Usuario.Tipo.PERSONAL,
        'codigo_personal': 'P0001', 'departamento': 'Ingeniería',
    },
    {
        'username': 'admin1', 'nombre': 'Simon Harth',
        'correo': 'simon@biblioteca.edu', 'tipo': Usuario.Tipo.ADMINISTRADOR,
        'codigo_administrador': 'A0001', 'cargo': 'Jefe de Biblioteca',
        'is_staff': True, 'is_superuser': True,
    },
]


PASSWORD_DEMO = 'biblioteca2026'


class Command(BaseCommand):
    help = 'Carga libros y usuarios de demostración.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset', action='store_true',
            help='Elimina datos existentes antes de cargar los de demo.'
        )

    def handle(self, *args, **opts):
        if opts['reset']:
            self.stdout.write(self.style.WARNING('Borrando datos previos...'))
            Reserva.objects.all().delete()
            Prestamo.objects.all().delete()
            Inventario.objects.all().delete()
            Libro.objects.all().delete()
            Usuario.objects.exclude(username='admin').delete()

        for data in USUARIOS_DEMO:
            user, created = Usuario.objects.get_or_create(
                username=data['username'],
                defaults={
                    'nombre': data['nombre'],
                    'correo': data['correo'],
                    'email': data['correo'],
                    'tipo': data['tipo'],
                    'codigo_estudiante': data.get('codigo_estudiante', ''),
                    'carrera': data.get('carrera', ''),
                    'codigo_personal': data.get('codigo_personal', ''),
                    'departamento': data.get('departamento', ''),
                    'codigo_administrador': data.get('codigo_administrador', ''),
                    'cargo': data.get('cargo', ''),
                    'is_staff': data.get('is_staff', False),
                    'is_superuser': data.get('is_superuser', False),
                },
            )
            user.set_password(PASSWORD_DEMO)
            user.save()
            tag = 'creado' if created else 'actualizado'
            self.stdout.write(self.style.SUCCESS(f'  Usuario {user.username} {tag}'))

        for isbn, titulo, autor, categoria, editorial, anio in LIBROS:
            libro, created = Libro.objects.get_or_create(
                isbn=isbn,
                defaults={
                    'titulo': titulo, 'autor': autor, 'categoria': categoria,
                    'editorial': editorial, 'anio_publicacion': anio,
                    'estado_disponibilidad': Libro.Disponibilidad.DISPONIBLE,
                },
            )
            Inventario.objects.get_or_create(
                libro=libro,
                defaults={'cantidad_total': 3, 'cantidad_disponible': 3},
            )
            tag = 'creado' if created else 'ya existía'
            self.stdout.write(f'  Libro "{libro.titulo}" {tag}')

        estudiante = Usuario.objects.filter(username='estudiante1').first()
        if estudiante:
            libros_qs = Libro.objects.all()[:2]
            for libro in libros_qs:
                Reserva.objects.get_or_create(
                    usuario=estudiante, libro=libro,
                    estado=Reserva.Estado.PENDIENTE,
                    defaults={
                        'fecha_reserva': timezone.now(),
                        'fecha_recogida': date.today() + timedelta(days=2),
                    },
                )
            tercer_libro = Libro.objects.all()[2:3].first()
            if tercer_libro:
                Prestamo.objects.get_or_create(
                    usuario=estudiante, libro=tercer_libro,
                    defaults={
                        'fecha_reserva': date.today() - timedelta(days=10),
                        'fecha_recojo': date.today() - timedelta(days=8),
                        'fecha_devolucion': date.today() - timedelta(days=1),
                        'estado_prestamo': Prestamo.Estado.DEVUELTO,
                    },
                )

        self.stdout.write(self.style.SUCCESS('Datos de demostración cargados.'))
        self.stdout.write(f'Contraseña para todos los usuarios demo: {PASSWORD_DEMO}')
