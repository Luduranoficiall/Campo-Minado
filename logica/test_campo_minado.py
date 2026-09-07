import pytest

from campo_minado import (
    FASE_AGUARDANDO,
    FASE_DERROTA,
    FASE_JOGANDO,
    FASE_VITORIA,
    alternar_bandeira,
    bandeiras_restantes,
    contar_minas_vizinhas,
    novo_jogo,
    revelar,
)


def test_novo_jogo_comeca_aguardando_sem_minas():
    estado = novo_jogo(5, 5, 3, semente=1)
    assert estado.fase == FASE_AGUARDANDO
    assert estado.minas == frozenset()
    assert estado.reveladas == frozenset()


def test_primeiro_clique_nunca_e_mina():
    # roda várias sementes diferentes: em nenhuma delas a célula clicada
    # (nem seus vizinhos, pela convenção do jogo) deveria virar mina.
    for semente in range(30):
        estado = novo_jogo(6, 6, 8, semente=semente)
        depois = revelar(estado, (3, 3))
        assert (3, 3) not in depois.minas
        assert depois.fase != FASE_DERROTA


def test_primeiro_clique_coloca_as_minas_e_muda_a_fase():
    estado = novo_jogo(5, 5, 3, semente=1)
    depois = revelar(estado, (0, 0))
    assert len(depois.minas) == 3
    assert depois.fase in (FASE_JOGANDO, FASE_VITORIA)


def test_revelar_celula_com_mina_termina_o_jogo():
    estado = novo_jogo(4, 4, 1, semente=1)
    # descobre onde a mina caiu revelando um canto primeiro, depois clica nela
    primeiro = revelar(estado, (0, 0))
    alvo = next(iter(primeiro.minas))
    depois = revelar(primeiro, alvo)
    assert depois.fase == FASE_DERROTA
    assert alvo in depois.reveladas


def test_revelar_celula_com_zero_minas_vizinhas_faz_cascata():
    # tabuleiro grande com poucas minas: o primeiro clique quase sempre abre
    # mais de uma célula de uma vez (cascata clássica do Campo Minado).
    estado = novo_jogo(10, 10, 5, semente=7)
    depois = revelar(estado, (5, 5))
    assert len(depois.reveladas) > 1


def test_revelar_celula_ja_sinalizada_e_ignorado():
    estado = novo_jogo(5, 5, 3, semente=1)
    comecado = revelar(estado, (4, 4))  # coloca as minas, define a fase
    sinalizado = alternar_bandeira(comecado, (0, 0))
    depois = revelar(sinalizado, (0, 0))
    assert depois == sinalizado


def test_alternar_bandeira_liga_e_desliga():
    estado = novo_jogo(5, 5, 3, semente=1)
    marcado = alternar_bandeira(estado, (1, 1))
    assert (1, 1) in marcado.sinalizadas
    desmarcado = alternar_bandeira(marcado, (1, 1))
    assert (1, 1) not in desmarcado.sinalizadas


def test_alternar_bandeira_em_celula_revelada_e_ignorado():
    estado = novo_jogo(5, 5, 3, semente=1)
    revelado = revelar(estado, (2, 2))
    depois = alternar_bandeira(revelado, (2, 2))
    assert depois == revelado


def test_bandeiras_restantes_conta_a_partir_do_total_de_minas():
    estado = novo_jogo(5, 5, 3, semente=1)
    assert bandeiras_restantes(estado) == 3
    marcado = alternar_bandeira(estado, (0, 0))
    assert bandeiras_restantes(marcado) == 2


def test_vitoria_quando_todas_as_celulas_seguras_sao_reveladas():
    # tabuleiro pequeno com só 1 mina: revela na força bruta todas as
    # células que não são a mina e confirma que o jogo declara vitória.
    estado = novo_jogo(3, 3, 1, semente=3)
    estado = revelar(estado, (0, 0))
    for x in range(3):
        for y in range(3):
            if (x, y) not in estado.minas:
                estado = revelar(estado, (x, y))
    assert estado.fase == FASE_VITORIA
    assert len(estado.reveladas) == 9 - 1


def test_revelar_depois_de_derrota_e_ignorado():
    estado = novo_jogo(4, 4, 1, semente=1)
    primeiro = revelar(estado, (0, 0))
    alvo = next(iter(primeiro.minas))
    perdido = revelar(primeiro, alvo)
    depois = revelar(perdido, (3, 3))
    assert depois == perdido


def test_contar_minas_vizinhas_bate_com_a_contagem_manual():
    estado = novo_jogo(3, 3, 0, semente=1)
    # força um layout de minas conhecido pra testar a contagem isoladamente
    estado_com_minas = estado.__class__(
        **{**estado.__dict__, "minas": frozenset({(0, 0), (2, 2)}), "fase": "jogando"}
    )
    assert contar_minas_vizinhas(estado_com_minas, (1, 1)) == 2
    assert contar_minas_vizinhas(estado_com_minas, (0, 1)) == 1
    assert contar_minas_vizinhas(estado_com_minas, (2, 0)) == 0


def test_reprodutibilidade_mesma_semente_gera_as_mesmas_minas():
    a = revelar(novo_jogo(8, 8, 10, semente=42), (0, 0))
    b = revelar(novo_jogo(8, 8, 10, semente=42), (0, 0))
    assert a.minas == b.minas


def test_numero_de_minas_maior_ou_igual_ao_total_de_celulas_e_invalido():
    with pytest.raises(ValueError):
        novo_jogo(2, 2, 4, semente=1)
