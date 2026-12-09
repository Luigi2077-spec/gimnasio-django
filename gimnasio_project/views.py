from django.shortcuts import render
from .decorators import valid_session_required


@valid_session_required
def inicio(request):
    return render(request, 'gimnasio/inicio.html')