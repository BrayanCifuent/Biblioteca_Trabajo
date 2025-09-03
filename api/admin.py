from django.contrib import admin
from .models import Comuna,Nacionalidad,Direccion,Biblioteca,Autor,Libro,Lector,Prestamo
for m in [Comuna,Nacionalidad,Direccion,Biblioteca,Autor,Libro,Lector,Prestamo]: admin.site.register(m)
