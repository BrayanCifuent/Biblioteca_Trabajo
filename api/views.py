
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Comuna,Nacionalidad,Direccion,Biblioteca,Autor,Libro,Lector,Prestamo
from .serializers import ComunaSerializer,NacionalidadSerializer,DireccionSerializer,BibliotecaSerializer,AutorSerializer,LibroSerializer,LectorSerializer,PrestamoSerializer

class BaseViewSet(viewsets.ModelViewSet): pass
class ComunaViewSet(BaseViewSet): queryset=Comuna.objects.all(); serializer_class=ComunaSerializer
class NacionalidadViewSet(BaseViewSet): queryset=Nacionalidad.objects.all(); serializer_class=NacionalidadSerializer
class DireccionViewSet(BaseViewSet): queryset=Direccion.objects.select_related("comuna").all(); serializer_class=DireccionSerializer
class BibliotecaViewSet(BaseViewSet): queryset=Biblioteca.objects.select_related("direccion").all(); serializer_class=BibliotecaSerializer
class AutorViewSet(BaseViewSet): queryset=Autor.objects.select_related("nacionalidad").all(); serializer_class=AutorSerializer
class LibroViewSet(BaseViewSet): queryset=Libro.objects.select_related("autor","biblioteca").all(); serializer_class=LibroSerializer
class LectorViewSet(BaseViewSet): queryset=Lector.objects.select_related("direccion","biblioteca").all(); serializer_class=LectorSerializer

class PrestamoViewSet(BaseViewSet):
    queryset=Prestamo.objects.select_related("libro","lector").all()
    serializer_class=PrestamoSerializer

    @action(detail=True,methods=["post"])
    def devolver(self,request,pk=None):
        p=self.get_object()
        if not p.pendiente: return Response({"detail":"El préstamo ya está devuelto."},status=status.HTTP_400_BAD_REQUEST)
        p.fecha_entrega=timezone.now(); p.save()
        return Response(self.get_serializer(p).data)

    @action(detail=True,methods=["post"])
    def aplazar(self,request,pk=None):
        dias=int(request.data.get("dias",7)); p=self.get_object()
        if not p.pendiente: return Response({"detail":"No se puede aplazar un préstamo devuelto."},status=status.HTTP_400_BAD_REQUEST)
        p.plazo_devolucion=p.plazo_devolucion+timezone.timedelta(days=dias); p.save()
        return Response(self.get_serializer(p).data)

    @action(detail=False,methods=["post"])
    def prestar(self,request):
        s=self.get_serializer(data=request.data); s.is_valid(raise_exception=True); p=s.save()
        return Response(self.get_serializer(p).data,status=status.HTTP_201_CREATED)
