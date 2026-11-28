from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.shortcuts import render
import requests
from rest_framework import generics

from .models import RegistroCotacao
from .serializers import RegistroCotacaoSerializer


def _pares_da_url():
    url = (settings.COTACAO_URL or '').strip()
    if not url:
        return ['USD-BRL', 'EUR-BRL', 'BTC-BRL']

    ultimo_segmento = url.rstrip('/').split('/')[-1]
    pares = [par.strip() for par in ultimo_segmento.split(',') if par.strip()]
    return pares or ['USD-BRL', 'EUR-BRL', 'BTC-BRL']


def consultar_cotacao(request):
    contexto = {}

    try:
        # timeout evita que a página fique esperando para sempre
        resposta = requests.get(settings.COTACAO_URL, timeout=5)
        resposta.raise_for_status()
        dados = resposta.json()

        if not isinstance(dados, dict):
            raise ValueError('Resposta da API não é um dicionário.')

        registros = []
        for par in _pares_da_url():
            origem, destino = par.split('-', 1)
            chave = f'{origem}{destino}'
            item = dados.get(chave)
            if item is None:
                continue

            bid = item.get('bid')
            if bid is None:
                raise KeyError(f'Campo bid ausente para {par}')

            registros.append(
                RegistroCotacao.objects.create(
                    moeda_origem=origem,
                    moeda_destino=destino,
                    valor=Decimal(str(bid)),
                )
            )

        if not registros:
            raise ValueError('Nenhuma cotação válida foi retornada.')

        contexto = {'sucesso': True, 'registros': registros, 'registro': registros[0]}

    except requests.exceptions.RequestException:
        contexto = {
            'erro': (
                'Não foi possível consultar a cotação agora. '
                'Tente novamente em instantes.'
            )
        }
    except (ValueError, KeyError, TypeError, InvalidOperation):
        # A API respondeu, mas em um formato inesperado.
        contexto = {'erro': 'A API externa respondeu em um formato inesperado.'}

    return render(request, 'painel/consultar.html', contexto)


class HistoricoCotacaoView(generics.ListAPIView):
    """Somente leitura: histórico do mais recente para o mais antigo."""

    serializer_class = RegistroCotacaoSerializer

    def get_queryset(self):
        return RegistroCotacao.objects.order_by('-data_hora_consulta', '-id')