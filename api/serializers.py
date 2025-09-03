
from rest_framework import serializers
from .models import Comuna,Nacionalidad,Direccion,Biblioteca,Autor,Libro,Lector,Prestamo
class ComunaSerializer(serializers.ModelSerializer):
    class Meta: model=Comuna; fields="__all__"
class NacionalidadSerializer(serializers.ModelSerializer):
    class Meta: model=Nacionalidad; fields="__all__"
class DireccionSerializer(serializers.ModelSerializer):
    comuna_detalle=ComunaSerializer(source="comuna",read_only=True)
    class Meta: model=Direccion; fields="__all__"
class BibliotecaSerializer(serializers.ModelSerializer):
    direccion_detalle=DireccionSerializer(source="direccion",read_only=True)
    class Meta: model=Biblioteca; fields="__all__"
class AutorSerializer(serializers.ModelSerializer):
    nacionalidad_detalle=NacionalidadSerializer(source="nacionalidad",read_only=True)
    class Meta: model=Autor; fields="__all__"
class LibroSerializer(serializers.ModelSerializer):
    autor_detalle=AutorSerializer(source="autor",read_only=True); biblioteca_detalle=BibliotecaSerializer(source="biblioteca",read_only=True); disponibles=serializers.IntegerField(read_only=True)
    class Meta: model=Libro; fields="__all__"
class LectorSerializer(serializers.ModelSerializer):
    direccion_detalle=DireccionSerializer(source="direccion",read_only=True); biblioteca_detalle=BibliotecaSerializer(source="biblioteca",read_only=True)
    class Meta: model=Lector; fields="__all__"
class PrestamoSerializer(serializers.ModelSerializer):
    libro_detalle=LibroSerializer(source="libro",read_only=True); lector_detalle=LectorSerializer(source="lector",read_only=True); pendiente=serializers.BooleanField(read_only=True)
    class Meta: model=Prestamo; fields="__all__"; read_only_fields=("fecha_prestamo","fecha_entrega")
