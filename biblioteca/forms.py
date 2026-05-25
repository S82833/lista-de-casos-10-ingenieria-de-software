from datetime import date, timedelta

from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Libro, Reserva


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Usuario',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Usuario',
            'autofocus': True,
        }),
    )
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Contraseña',
        }),
    )


class BuscarLibroForm(forms.Form):
    termino = forms.CharField(
        label='Buscar',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar libro por título, autor o ISBN',
        }),
    )
    categoria = forms.CharField(
        label='Categoría',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Categoría',
        }),
    )


class ReservaForm(forms.ModelForm):
    fecha_recogida = forms.DateField(
        label='Fecha de recogida',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        initial=lambda: date.today() + timedelta(days=1),
    )

    class Meta:
        model = Reserva
        fields = ['fecha_recogida']


class LibroForm(forms.ModelForm):
    class Meta:
        model = Libro
        fields = [
            'isbn', 'titulo', 'autor', 'categoria',
            'editorial', 'anio_publicacion', 'estado_disponibilidad',
        ]
        widgets = {
            'isbn': forms.TextInput(attrs={'class': 'form-control'}),
            'titulo': forms.TextInput(attrs={'class': 'form-control'}),
            'autor': forms.TextInput(attrs={'class': 'form-control'}),
            'categoria': forms.TextInput(attrs={'class': 'form-control'}),
            'editorial': forms.TextInput(attrs={'class': 'form-control'}),
            'anio_publicacion': forms.NumberInput(attrs={'class': 'form-control'}),
            'estado_disponibilidad': forms.Select(attrs={'class': 'form-select'}),
        }
