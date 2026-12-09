from django.contrib import admin
from django.urls import path, include
from .views import inicio
from .auth_views import (
    ApiTokenObtainPairSerializer,
    ApiTokenRefreshSerializer,
    api_logout,
)
from .docs_views import openapi_schema, swagger_ui
from django.contrib.auth import views as auth_views
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


class ApiTokenObtainPairView(TokenObtainPairView):
    serializer_class = ApiTokenObtainPairSerializer


class ApiTokenRefreshView(TokenRefreshView):
    serializer_class = ApiTokenRefreshSerializer

urlpatterns = [
    path('', inicio, name='inicio'),
    path('admin/', admin.site.urls),
    path(
        'login/',
        auth_views.LoginView.as_view(template_name='registration/login.html'),
        name='login',
    ),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    # Aplicaciones
    path('planes/', include('planes.urls')),
    path('socios/', include('socios.urls')),

    # Autenticación API
    path('api/token/', ApiTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', ApiTokenRefreshView.as_view(), name='token_refresh'),
    path('api/logout/', api_logout, name='api_logout'),
    path('api/docs/', swagger_ui, name='api_docs'),
    path('api/schema/', openapi_schema, name='api_schema'),
]