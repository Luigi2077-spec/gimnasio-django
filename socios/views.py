from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Socio
from .forms import SocioForm
from .serializers import SocioSerializer


# ==========================================
# VISTAS WEB DE SOCIOS
# ==========================================

@login_required
def lista_socios(request):
    socios = Socio.objects.select_related('plan').all()
    return render(request, 'socios/lista_socios.html', {'socios': socios})


@login_required
def crear_socio(request):
    if request.method == 'POST':
        formulario = SocioForm(request.POST)
        if formulario.is_valid():
            formulario.save()
            return redirect('lista_socios')
    else:
        formulario = SocioForm()

    return render(request, 'socios/crear_socio.html', {
        'form': formulario,
        'formulario': formulario
    })


@login_required
def editar_socio(request, pk):
    socio = get_object_or_404(Socio, pk=pk)
    if request.method == 'POST':
        formulario = SocioForm(request.POST, instance=socio)
        if formulario.is_valid():
            formulario.save()
            return redirect('lista_socios')
    else:
        formulario = SocioForm(instance=socio)

    return render(request, 'socios/editar_socio.html', {
        'form': formulario,
        'formulario': formulario,
        'socio': socio
    })


@login_required
def eliminar_socio(request, pk):
    socio = get_object_or_404(Socio, pk=pk)
    if request.method == 'POST':
        socio.delete()
        return redirect('lista_socios')

    return render(request, 'socios/eliminar_socio.html', {'socio': socio})


# ==========================================
# API REST DE SOCIOS
# ==========================================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def api_lista_socios(request):
    if request.method == 'GET':
        socios = Socio.objects.select_related('plan').all().order_by('id')
        serializer = SocioSerializer(socios, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = SocioSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def api_detalle_socio(request, pk):
    socio = get_object_or_404(Socio.objects.select_related('plan'), pk=pk)

    if request.method == 'GET':
        serializer = SocioSerializer(socio)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method == 'PUT':
        serializer = SocioSerializer(socio, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    socio.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
