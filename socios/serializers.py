from django import forms
from rest_framework import serializers

from .models import Socio
from .forms import validar_rut, validar_telefono


class SocioSerializer(serializers.ModelSerializer):

    def validate_rut(self, value):
        try:
            return validar_rut(value)
        except forms.ValidationError as error:
            raise serializers.ValidationError(error.messages)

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
