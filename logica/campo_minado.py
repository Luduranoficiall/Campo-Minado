"""Lógica pura do Campo Minado: sem I/O, sem DOM. Testável com pytest local
e roda o mesmo arquivo dentro do navegador via Pyodide (ver web/ponte.py).

Estado é imutável: toda função devolve um EstadoJogo novo (ou o mesmo, sem
alteração, quando a ação é inválida — mesmo padrão de "decisão ignorada" dos
outros jogos do portfólio).
"""

from __future__ import annotations

import random
from dataclasses import dataclass, replace
from typing import FrozenSet, Tuple

Celula = Tuple[int, int]

FASE_AGUARDANDO = "aguardando"  # antes do primeiro clique, minas ainda não existem
FASE_JOGANDO = "jogando"
FASE_VITORIA = "vitoria"
FASE_DERROTA = "derrota"


@dataclass(frozen=True)
class EstadoJogo:
    largura: int
    altura: int
    num_minas: int
    semente: int
    minas: FrozenSet[Celula]
    reveladas: FrozenSet[Celula]
    sinalizadas: FrozenSet[Celula]
    fase: str


def novo_jogo(largura: int, altura: int, num_minas: int, semente: int) -> EstadoJogo:
    if num_minas >= largura * altura:
        raise ValueError("número de minas precisa ser menor que o total de células")
    return EstadoJogo(
        largura=largura,
        altura=altura,
        num_minas=num_minas,
        semente=semente,
        minas=frozenset(),
        reveladas=frozenset(),
        sinalizadas=frozenset(),
        fase=FASE_AGUARDANDO,
    )


def _vizinhas(estado: EstadoJogo, celula: Celula) -> list[Celula]:
    x, y = celula
    vizinhas = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            nx, ny = x + dx, y + dy
            if 0 <= nx < estado.largura and 0 <= ny < estado.altura:
                vizinhas.append((nx, ny))
    return vizinhas


def _colocar_minas(estado: EstadoJogo, celula_segura: Celula) -> FrozenSet[Celula]:
    """Sorteia as minas evitando a célula do primeiro clique e os vizinhos
    dela — convenção padrão de Campo Minado pra garantir que o primeiro
    clique nunca seja uma mina (nem fique cercado só de minas)."""
    proibidas = {celula_segura, *_vizinhas(estado, celula_segura)}
    candidatas = [
        (x, y)
        for x in range(estado.largura)
        for y in range(estado.altura)
        if (x, y) not in proibidas
    ]
    rng = random.Random(estado.semente)
    quantidade = min(estado.num_minas, len(candidatas))
    return frozenset(rng.sample(candidatas, quantidade))


def contar_minas_vizinhas(estado: EstadoJogo, celula: Celula) -> int:
    return sum(1 for v in _vizinhas(estado, celula) if v in estado.minas)


def _total_celulas_seguras(estado: EstadoJogo) -> int:
    return estado.largura * estado.altura - len(estado.minas)


def _revelar_em_cascata(estado: EstadoJogo, origem: Celula) -> FrozenSet[Celula]:
    """Revela a célula e, se o número de minas vizinhas for 0, continua
    revelando os vizinhos em cascata (flood fill clássico do Campo Minado)."""
    reveladas = set(estado.reveladas)
    pilha = [origem]
    while pilha:
        atual = pilha.pop()
        if atual in reveladas or atual in estado.minas:
            continue
        reveladas.add(atual)
        if contar_minas_vizinhas(estado, atual) == 0:
            for vizinha in _vizinhas(estado, atual):
                if vizinha not in reveladas and vizinha not in estado.sinalizadas:
                    pilha.append(vizinha)
    return frozenset(reveladas)


def revelar(estado: EstadoJogo, celula: Celula) -> EstadoJogo:
    if estado.fase not in (FASE_AGUARDANDO, FASE_JOGANDO):
        return estado
    if celula in estado.sinalizadas or celula in estado.reveladas:
        return estado

    if estado.fase == FASE_AGUARDANDO:
        minas = _colocar_minas(estado, celula)
        estado = replace(estado, minas=minas, fase=FASE_JOGANDO)

    if celula in estado.minas:
        return replace(estado, reveladas=estado.reveladas | {celula}, fase=FASE_DERROTA)

    reveladas = _revelar_em_cascata(estado, celula)
    fase = FASE_VITORIA if len(reveladas) == _total_celulas_seguras(estado) else FASE_JOGANDO
    return replace(estado, reveladas=reveladas, fase=fase)


def alternar_bandeira(estado: EstadoJogo, celula: Celula) -> EstadoJogo:
    if estado.fase not in (FASE_AGUARDANDO, FASE_JOGANDO):
        return estado
    if celula in estado.reveladas:
        return estado

    if celula in estado.sinalizadas:
        return replace(estado, sinalizadas=estado.sinalizadas - {celula})
    return replace(estado, sinalizadas=estado.sinalizadas | {celula})


def bandeiras_restantes(estado: EstadoJogo) -> int:
    return estado.num_minas - len(estado.sinalizadas)
