from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render


def swagger_ui(request):
    return render(request, "api/swagger_ui.html")


def openapi_schema(request):
    schema_path = settings.BASE_DIR / "docs" / "openapi.yaml"
    return HttpResponse(
        schema_path.read_text(encoding="utf-8"),
        content_type="application/yaml",
    )
