from django import forms
from rest_framework import serializers

from .models import Socio
from .forms import validar_rut, validar_telefono


class SocioSerializer(serializers.ModelSerializer):
    # La unicidad se comprueba después de normalizar el RUT para evitar
    # duplicados con formatos distintos (por ejemplo, con puntos).
    rut = serializers.CharField(validators=[])

    def validate_rut(self, value):
        try:
            rut_normalizado = validar_rut(value)
        except forms.ValidationError as error:
            raise serializers.ValidationError(error.messages)

        socios_existentes = Socio.objects.filter(rut=rut_normalizado)
        if self.instance is not None:
            socios_existentes = socios_existentes.exclude(pk=self.instance.pk)
        if socios_existentes.exists():
            raise serializers.ValidationError(
                'Ya existe un socio registrado con este RUT.'
            )
        return rut_normalizado

    def validate_telefono(self, value):
        try:
            return validar_telefono(value)
        except forms.ValidationError as error:
            raise serializers.ValidationError(error.messages)

    def validate_plan(self, value):
        # La interfaz web solo permite asignar planes activos a socios nuevos
        # o cambiar a otro plan. Se conserva el plan actual si fue desactivado.
        if value is not None and not value.activo:
            plan_actual_id = getattr(self.instance, 'plan_id', None)
            if plan_actual_id != value.pk:
                raise serializers.ValidationError(
                    'No se puede asignar un plan que está inactivo.'
                )
        return value

    class Meta:
        model = Socio
        fields = '__all__'
        read_only_fields = ('fecha_inscripcion',)
