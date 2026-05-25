# Sistema de Reservación en Línea — Biblioteca Universitaria

Trabajo Final IS2 — Grupo N° 01 (USIL). Implementación en **Python 3 + Django 5 + SQLite**,
siguiendo al pie de la letra los diagramas elaborados por el grupo (casos de uso,
modelo de dominio, robustez, secuencia, modelo de clases, arquitectura MVC,
componentes y despliegue).

## Mapeo diagrama → código

| Diagrama UML | Implementación |
|---|---|
| Modelo de Dominio (`diagramas/page06_img04.png`) | `biblioteca/models.py` |
| Modelo de Clases de diseño (`diagramas/page11_img05.png`) | `models.py` + `services.py` + `forms.py` |
| Arquitectura MVC (`diagramas/page10_img04.png`) | View = templates / Controller = views.py + services.py / Model = models.py |
| Diagrama de Secuencia (`diagramas/page11_img04.png`) | `views.reservar_libro` → `ControlReservas.crear_reserva` → `Reserva.crear_reserva` |
| Diagrama de Componentes (`diagramas/page12_img04.png`) | Frontend HTML/CSS/JS (Bootstrap) + Controller (views) + Service + DAO (Django ORM) + SQLite |
| Diagrama de Despliegue (`diagramas/page12_img05.png`) | Servidor Web (Django runserver / WSGI) + SQLite + clientes navegador |
| Prototipo Interfaz de Reservas (`diagramas/page05_img04.png`) | `templates/biblioteca/mis_reservas.html` y `buscar_libro.html` |
| Prototipo Interfaz de Administración (`diagramas/page05_img05.png`) | `templates/biblioteca/admin_panel.html`, `inventario.html`, `reportes.html` |

## Cómo ejecutar

```bash
# 1) Instalar dependencias
pip install "django>=5.0,<6" Pillow

# 2) Aplicar migraciones (crea biblioteca.db con SQLite)
python manage.py migrate

# 3) Cargar datos de demostración (libros + usuarios)
python manage.py seed_demo

# 4) Levantar el servidor
python manage.py runserver
```

Abrir <http://127.0.0.1:8000/>.

## Usuarios de prueba

Todos con contraseña **`biblioteca2026`**.

| Usuario | Tipo | Pantalla inicial |
|---|---|---|
| `estudiante1` | Estudiante | Buscar libros / Mis reservas |
| `estudiante2` | Estudiante | Buscar libros / Mis reservas |
| `profesor1` | Personal Académico | Buscar libros / Mis reservas |
| `admin1` | Administrador | Panel de administración |

## Casos de uso implementados

- **Autenticarse** — `/login/`
- **Buscar Libro** — `/libros/?termino=...&categoria=...`
- **Verificar Disponibilidad** — `/libros/<id>/`
- **Reservar Libro** — `/libros/<id>/reservar/`
- **Consultar Reserva** — `/mis-reservas/`
- **Cancelar Reserva** — POST `/reservas/<id>/cancelar/`
- **Ver Historial de Reservas y Préstamos** — `/historial/`
- **Gestionar Reservas (Aprobar / Rechazar)** — `/admin-bib/reservas/`
- **Administrar Inventario (Agregar / Editar / Eliminar Libro)** — `/admin-bib/inventario/`
- **Generar Reportes** — `/admin-bib/reportes/`

## Estructura

```
.
├── manage.py
├── sistema_biblioteca/        # Proyecto Django (settings, urls raíz)
├── biblioteca/                # App principal
│   ├── models.py              # Entidades (Usuario, Libro, Reserva, ...)
│   ├── services.py            # ControlReservas (capa Controller)
│   ├── forms.py               # Boundary forms
│   ├── views.py               # Vistas por caso de uso
│   ├── urls.py
│   ├── admin.py               # Django admin
│   ├── management/commands/
│   │   └── seed_demo.py       # Carga datos demo
│   └── migrations/
├── templates/biblioteca/      # HTML + Bootstrap (refleja los prototipos)
├── diagramas/                 # Diagramas extraídos del PDF
└── pdf_text.txt               # Texto extraído del PDF de la actividad
```

## Notas

- La autenticación usa el modelo personalizado `biblioteca.Usuario` (extiende `AbstractUser`) con los atributos del modelo de dominio (`nombre`, `correo`, `tipo`, `estado`, etc.).
- `Usuario.autenticarse()`, `Libro.consultar_disponibilidad()`, `Reserva.crear_reserva()` y `Reserva.guardar_reserva()` se mantienen como métodos del modelo para coincidir 1-a-1 con el diagrama de clases.
- La separación **Boundary** (`InterfazBusqueda` / `InterfazReservas`) ↔ **Control** (`ControlReservas`) ↔ **Entity** (`Libro` / `Reserva` / `Usuario`) se mantiene aunque Django no lo exija — corresponde al modelo de clases.
