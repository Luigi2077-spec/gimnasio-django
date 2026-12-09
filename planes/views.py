from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Plan
from .forms import PlanForm
from .serializers import PlanSerializer


# ==========================================
# VISTAS WEB DE PLANES
# ==========================================

@login_required
def lista_planes(request):
    planes = Plan.objects.all()
    return render(request, 'planes/lista_planes.html', {'planes': planes})


@login_required
def crear_plan(request):
    if request.method == 'POST':
        formulario = PlanForm(request.POST)
        if formulario.is_valid():
            formulario.save()
            return redirect('lista_planes')
    else:
        formulario = PlanForm()

    return render(request, 'planes/formulario_plan.html', {
        'formulario': formulario
    })


@login_required
def editar_plan(request, pk):
    plan = get_object_or_404(Plan, pk=pk)
    if request.method == 'POST':
        formulario = PlanForm(request.POST, instance=plan)
        if formulario.is_valid():
            formulario.save()
            return redirect('lista_planes')
    else:
        formulario = PlanForm(instance=plan)

    return render(request, 'planes/formulario_plan.html', {
        'formulario': formulario
    })


@login_required
def eliminar_plan(request, pk):
    plan = get_object_or_404(Plan, pk=pk)
    if request.method == 'POST':
        plan.delete()
        return redirect('lista_planes')

    return render(request, 'planes/eliminar_plan.html', {'plan': plan})


# ==========================================
# API REST DE PLANES
# ==========================================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def api_lista_planes(request):
    if request.method == 'GET':
        planes = Plan.objects.all().order_by('id')
        serializer = PlanSerializer(planes, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = PlanSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def api_detalle_plan(request, pk):
    plan = get_object_or_404(Plan, pk=pk)

    if request.method == 'GET':
        serializer = PlanSerializer(plan)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method == 'PUT':
        serializer = PlanSerializer(plan, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    plan.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
