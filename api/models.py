
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
class Comuna(models.Model):
    codigo=models.CharField(max_length=5,unique=True); nombre=models.CharField(max_length=120)
    def __str__(self): return f"{self.nombre} ({self.codigo})"
class Nacionalidad(models.Model):
    pais=models.CharField(max_length=120); nacionalidad=models.CharField(max_length=120,unique=True)
    def __str__(self): return self.nacionalidad
class Direccion(models.Model):
    comuna=models.ForeignKey(Comuna,on_delete=models.PROTECT,related_name="direcciones")
    calle=models.CharField(max_length=180); numero=models.CharField(max_length=20); departamento=models.CharField(max_length=20,blank=True,null=True)
    def __str__(self):
        dpto=f" Depto {self.departamento}" if self.departamento else ""
        return f"{self.calle} {self.numero}{dpto}, {self.comuna.nombre}"
class Biblioteca(models.Model):
    nombre=models.CharField(max_length=160,unique=True); direccion=models.ForeignKey(Direccion,on_delete=models.PROTECT,related_name="bibliotecas")
    def __str__(self): return self.nombre
class Autor(models.Model):
    nombre=models.CharField(max_length=160); nacionalidad=models.ForeignKey(Nacionalidad,on_delete=models.PROTECT,related_name="autores"); bio=models.TextField(blank=True)
    def __str__(self): return self.nombre
class Libro(models.Model):
    titulo=models.CharField(max_length=220); autor=models.ForeignKey(Autor,on_delete=models.PROTECT,related_name="libros"); paginas=models.PositiveIntegerField(); copias=models.PositiveIntegerField(default=1); biblioteca=models.ForeignKey(Biblioteca,on_delete=models.CASCADE,related_name="libros"); habilitado=models.BooleanField(default=True)
    class Meta: unique_together=("titulo","autor","biblioteca")
    def __str__(self): return f"{self.titulo} - {self.autor.nombre}"
    @property
    def disponibles(self):
        abiertos=self.prestamos.filter(fecha_entrega__isnull=True).count()
        return max(0,self.copias - abiertos)
class Lector(models.Model):
    rut=models.BigIntegerField(); digito_verificador=models.CharField(max_length=1); nombre=models.CharField(max_length=160); direccion=models.ForeignKey(Direccion,on_delete=models.PROTECT,related_name="lectores"); biblioteca=models.ForeignKey(Biblioteca,on_delete=models.PROTECT,related_name="lectores"); habilitado=models.BooleanField(default=True)
    class Meta: unique_together=("rut","digito_verificador")
    def __str__(self): return f"{self.nombre} ({self.rut}-{self.digito_verificador})"
class Prestamo(models.Model):
    libro=models.ForeignKey(Libro,on_delete=models.PROTECT,related_name="prestamos"); lector=models.ForeignKey(Lector,on_delete=models.PROTECT,related_name="prestamos"); fecha_prestamo=models.DateTimeField(default=timezone.now); plazo_devolucion=models.DateTimeField(); fecha_entrega=models.DateTimeField(blank=True,null=True)
    class Meta: ordering=["-fecha_prestamo"]
    def __str__(self):
        estado="Devuelto" if self.fecha_entrega else "Pendiente"
        return f"{self.libro.titulo} → {self.lector.nombre} ({estado})"
    def clean(self):
        if not self.lector.habilitado: raise ValidationError("El lector no está habilitado.")
        if not self.libro.habilitado: raise ValidationError("El libro no está habilitado.")
        if not self.pk and self.libro.disponibles <= 0: raise ValidationError("No hay copias disponibles del libro.")
    def save(self,*args,**kwargs):
        self.clean(); super().save(*args,**kwargs)
    @property
    def pendiente(self): return self.fecha_entrega is None
