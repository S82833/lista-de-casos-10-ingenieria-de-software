from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class Usuario(AbstractUser):
    class Tipo(models.TextChoices):
        ESTUDIANTE = 'ESTUDIANTE', 'Estudiante'
        PERSONAL = 'PERSONAL', 'Personal Académico'
        ADMINISTRADOR = 'ADMINISTRADOR', 'Administrador'

    class Estado(models.TextChoices):
        ACTIVO = 'ACTIVO', 'Activo'
        INACTIVO = 'INACTIVO', 'Inactivo'

    nombre = models.CharField(max_length=120)
    correo = models.EmailField(unique=True)
    tipo = models.CharField(max_length=20, choices=Tipo.choices, default=Tipo.ESTUDIANTE)
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.ACTIVO)

    codigo_estudiante = models.CharField(max_length=20, blank=True, default='')
    carrera = models.CharField(max_length=120, blank=True, default='')
    codigo_personal = models.CharField(max_length=20, blank=True, default='')
    departamento = models.CharField(max_length=120, blank=True, default='')
    codigo_administrador = models.CharField(max_length=20, blank=True, default='')
    cargo = models.CharField(max_length=120, blank=True, default='')

    REQUIRED_FIELDS = ['correo', 'nombre']

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    @property
    def idUsuario(self):
        return self.pk

    def autenticarse(self, password: str) -> bool:
        return self.check_password(password) and self.estado == self.Estado.ACTIVO

    @property
    def es_estudiante(self):
        return self.tipo == self.Tipo.ESTUDIANTE

    @property
    def es_personal(self):
        return self.tipo == self.Tipo.PERSONAL

    @property
    def es_administrador(self):
        return self.tipo == self.Tipo.ADMINISTRADOR or self.is_superuser

    def __str__(self):
        return f'{self.nombre} ({self.get_tipo_display()})'


class Libro(models.Model):
    class Disponibilidad(models.TextChoices):
        DISPONIBLE = 'DISPONIBLE', 'Disponible'
        RESERVADO = 'RESERVADO', 'Reservado'
        PRESTADO = 'PRESTADO', 'Prestado'
        NO_DISPONIBLE = 'NO_DISPONIBLE', 'No disponible'

    isbn = models.CharField(max_length=20, unique=True)
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=200)
    categoria = models.CharField(max_length=100)
    editorial = models.CharField(max_length=120, blank=True, default='')
    anio_publicacion = models.PositiveIntegerField(null=True, blank=True)
    estado_disponibilidad = models.CharField(
        max_length=20,
        choices=Disponibilidad.choices,
        default=Disponibilidad.DISPONIBLE,
    )

    class Meta:
        verbose_name = 'Libro'
        verbose_name_plural = 'Libros'
        ordering = ['titulo']

    @property
    def idLibro(self):
        return self.pk

    @property
    def disponible(self) -> bool:
        return self.estado_disponibilidad == self.Disponibilidad.DISPONIBLE

    def consultar_disponibilidad(self) -> str:
        return self.get_estado_disponibilidad_display()

    def __str__(self):
        return f'{self.titulo} — {self.autor}'


class Reserva(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'PENDIENTE', 'Pendiente'
        APROBADA = 'APROBADA', 'Aprobada'
        RECHAZADA = 'RECHAZADA', 'Rechazada'
        CANCELADA = 'CANCELADA', 'Cancelada'
        COMPLETADA = 'COMPLETADA', 'Completada'

    usuario = models.ForeignKey(
        'Usuario', on_delete=models.CASCADE, related_name='reservas'
    )
    libro = models.ForeignKey(
        Libro, on_delete=models.CASCADE, related_name='reservas'
    )
    fecha_reserva = models.DateTimeField(default=timezone.now)
    fecha_recogida = models.DateField()
    estado = models.CharField(
        max_length=20, choices=Estado.choices, default=Estado.PENDIENTE
    )

    class Meta:
        verbose_name = 'Reserva'
        verbose_name_plural = 'Reservas'
        ordering = ['-fecha_reserva']

    @property
    def idReserva(self):
        return self.pk

    def crear_reserva(self):
        self.estado = self.Estado.PENDIENTE
        self.save()
        if self.libro.estado_disponibilidad == Libro.Disponibilidad.DISPONIBLE:
            self.libro.estado_disponibilidad = Libro.Disponibilidad.RESERVADO
            self.libro.save(update_fields=['estado_disponibilidad'])

    def guardar_reserva(self):
        self.save()

    def cancelar(self):
        self.estado = self.Estado.CANCELADA
        self.save(update_fields=['estado'])
        otras_activas = Reserva.objects.filter(
            libro=self.libro,
            estado__in=[self.Estado.PENDIENTE, self.Estado.APROBADA],
        ).exclude(pk=self.pk).exists()
        if not otras_activas:
            self.libro.estado_disponibilidad = Libro.Disponibilidad.DISPONIBLE
            self.libro.save(update_fields=['estado_disponibilidad'])

    def __str__(self):
        return f'Reserva #{self.pk} — {self.libro.titulo} ({self.usuario.nombre})'


class Prestamo(models.Model):
    class Estado(models.TextChoices):
        ACTIVO = 'ACTIVO', 'Activo'
        DEVUELTO = 'DEVUELTO', 'Devuelto'
        VENCIDO = 'VENCIDO', 'Vencido'

    usuario = models.ForeignKey(
        'Usuario', on_delete=models.CASCADE, related_name='prestamos'
    )
    libro = models.ForeignKey(
        Libro, on_delete=models.CASCADE, related_name='prestamos'
    )
    fecha_reserva = models.DateField(default=timezone.now)
    fecha_recojo = models.DateField(default=timezone.now)
    fecha_devolucion = models.DateField(null=True, blank=True)
    estado_prestamo = models.CharField(
        max_length=20, choices=Estado.choices, default=Estado.ACTIVO
    )

    class Meta:
        verbose_name = 'Préstamo'
        verbose_name_plural = 'Préstamos'
        ordering = ['-fecha_recojo']

    @property
    def idPrestamo(self):
        return self.pk

    def __str__(self):
        return f'Préstamo #{self.pk} — {self.libro.titulo}'


class Inventario(models.Model):
    libro = models.OneToOneField(
        Libro, on_delete=models.CASCADE, related_name='inventario'
    )
    cantidad_total = models.PositiveIntegerField(default=1)
    cantidad_disponible = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = 'Inventario'
        verbose_name_plural = 'Inventarios'

    @property
    def idInventario(self):
        return self.pk

    def __str__(self):
        return f'Inv. {self.libro.titulo} ({self.cantidad_disponible}/{self.cantidad_total})'


class Reporte(models.Model):
    class Tipo(models.TextChoices):
        LIBROS_MAS_PRESTADOS = 'LIBROS_MAS_PRESTADOS', 'Libros más prestados'
        RESERVAS_POR_MES = 'RESERVAS_POR_MES', 'Reservas por mes'
        USUARIOS_ACTIVOS = 'USUARIOS_ACTIVOS', 'Usuarios activos'
        INVENTARIO_GENERAL = 'INVENTARIO_GENERAL', 'Inventario general'

    tipo_reporte = models.CharField(max_length=40, choices=Tipo.choices)
    fecha_generacion = models.DateTimeField(default=timezone.now)
    generado_por = models.ForeignKey(
        'Usuario', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reportes',
    )
    contenido = models.JSONField(default=dict)

    class Meta:
        verbose_name = 'Reporte'
        verbose_name_plural = 'Reportes'
        ordering = ['-fecha_generacion']

    @property
    def idReporte(self):
        return self.pk

    def __str__(self):
        return f'{self.get_tipo_reporte_display()} — {self.fecha_generacion:%Y-%m-%d %H:%M}'
