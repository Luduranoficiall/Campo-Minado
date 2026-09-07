"""Ponte entre a lógica pura (logica/campo_minado.py) e a interface em
JavaScript. Só serialização JSON e um estado global de módulo (é um jogo de
um tabuleiro só, não precisa de mais que isso) — nenhuma regra de jogo mora
aqui, só tradução.
"""

import json

from campo_minado import (
    FASE_DERROTA,
    alternar_bandeira,
    bandeiras_restantes,
    contar_minas_vizinhas,
    novo_jogo,
    revelar,
)

_estado_atual = None


def _estado_para_json():
    estado = _estado_atual
    numeros = {}
    for celula in estado.reveladas:
        if celula not in estado.minas:
            numeros[f"{celula[0]},{celula[1]}"] = contar_minas_vizinhas(estado, celula)

    minas_visiveis = list(estado.minas) if estado.fase == FASE_DERROTA else []

    return json.dumps({
        "largura": estado.largura,
        "altura": estado.altura,
        "reveladas": [list(c) for c in estado.reveladas],
        "sinalizadas": [list(c) for c in estado.sinalizadas],
        "minasVisiveis": [list(c) for c in minas_visiveis],
        "numeros": numeros,
        "fase": estado.fase,
        "bandeirasRestantes": bandeiras_restantes(estado),
    })


def iniciar_novo_jogo(largura, altura, num_minas, semente):
    global _estado_atual
    _estado_atual = novo_jogo(largura, altura, num_minas, semente)
    return _estado_para_json()


def revelar_celula(x, y):
    global _estado_atual
    _estado_atual = revelar(_estado_atual, (x, y))
    return _estado_para_json()


def alternar_bandeira_celula(x, y):
    global _estado_atual
    _estado_atual = alternar_bandeira(_estado_atual, (x, y))
    return _estado_para_json()
