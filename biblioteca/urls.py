from django.urls import path

from . import views

app_name = 'biblioteca'

urlpatterns = [
    path('', views.login_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('libros/', views.buscar_libro, name='buscar_libro'),
    path('libros/<int:id_libro>/', views.detalle_libro, name='detalle_libro'),
    path('libros/<int:id_libro>/reservar/', views.reservar_libro, name='reservar_libro'),

    path('mis-reservas/', views.mis_reservas, name='mis_reservas'),
    path('reservas/<int:id_reserva>/cancelar/', views.cancelar_reserva, name='cancelar_reserva'),
    path('historial/', views.historial, name='historial'),

    path('admin-bib/', views.admin_panel, name='admin_panel'),
    path('admin-bib/inventario/', views.inventario, name='inventario'),
    path('admin-bib/inventario/nuevo/', views.agregar_libro, name='agregar_libro'),
    path('admin-bib/inventario/<int:id_libro>/editar/', views.editar_libro, name='editar_libro'),
    path('admin-bib/inventario/<int:id_libro>/eliminar/', views.eliminar_libro, name='eliminar_libro'),

    path('admin-bib/reservas/', views.gestionar_reservas, name='gestionar_reservas'),
    path('admin-bib/reservas/<int:id_reserva>/aprobar/', views.aprobar_reserva, name='aprobar_reserva'),
    path('admin-bib/reservas/<int:id_reserva>/rechazar/', views.rechazar_reserva, name='rechazar_reserva'),

    path('admin-bib/reportes/', views.reportes, name='reportes'),
]
