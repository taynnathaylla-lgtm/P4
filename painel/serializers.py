from rest_framework import serializers

from .models import RegistroCotacao


class RegistroCotacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistroCotacao
        fields = '__all__'
        read_only_fields = ('data_hora_consulta',)