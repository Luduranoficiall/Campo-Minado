# Campo Minado

Campo Minado clássico: descubra todas as células seguras sem detonar uma mina. Toque pra
revelar, marque bandeira nas que você acha que são mina. Primeiro clique nunca é mina — convenção
padrão do gênero.

**A lógica do jogo é Python de verdade**, testada localmente com `pytest` e rodando **o mesmo
arquivo**, sem modificar uma linha, dentro do navegador via [Pyodide](https://pyodide.org)
(Python compilado pra WebAssembly). Terceiro projeto do portfólio nessa "linguagem que não é
nativa de navegador, mas roda lá mesmo assim", depois dos dois jogos em Lua.

## Índice

- [Como jogar](#como-jogar)
- [Como rodar localmente](#como-rodar-localmente)
- [Como funciona](#como-funciona)
- [Arquitetura: mesmo Python nos dois lados](#arquitetura-mesmo-python-nos-dois-lados)
- [Testes](#testes)
- [Estrutura de arquivos](#estrutura-de-arquivos)
- [Deploy](#deploy)
- [O que é MVP de propósito](#o-que-é-mvp-de-propósito)

## Como jogar

- Toque numa célula pra revelar.
- Clique direito (desktop) ou o botão "Modo: Bandeira" (qualquer plataforma) marca/desmarca
  bandeira numa célula.
- Revelar todas as células que não são mina = vitória. Revelar uma mina = fim de jogo.

## Como rodar localmente

Não precisa de build nenhum pra jogar:

```bash
python3 -m http.server 8080
```

Abre `http://localhost:8080`. O Pyodide (~13MB de runtime + biblioteca padrão do Python
compilados pra WASM) já vem vendorizado em `vendor/pyodide/`, carrega direto sem depender de CDN
externo.

Pra rodar os testes da lógica (precisa de Python 3 e `pytest` instalados):

```bash
cd logica
pip install pytest
pytest -v
```

## Como funciona

`novo_jogo(largura, altura, num_minas, semente)` cria o estado inicial sem minas ainda — elas só
são sorteadas no primeiro clique (`_colocar_minas`), evitando a célula clicada e os vizinhos dela,
pra garantir que o primeiro clique nunca seja mina nem fique cercado só de minas. `revelar` abre
uma célula; se o número de minas vizinhas for 0, abre em cascata (flood fill) todos os vizinhos
conectados, clássico do Campo Minado. `alternar_bandeira` liga/desliga a marcação numa célula
ainda oculta. Vence quando todas as células que não são mina estão reveladas.

## Arquitetura: mesmo Python nos dois lados

```
logica/campo_minado.py       lógica pura (testada com pytest, sem nenhuma dependência)
web/ponte.py                   serializa o estado pra JSON, chamado pelo JS
web/main.js                     DOM, eventos, carrega o Pyodide e injeta os dois .py
```

O ponto central: `logica/campo_minado.py` é o **mesmo arquivo, byte a byte**, usado nos dois
lugares. Localmente, `pytest` importa ele normalmente como qualquer módulo Python. No navegador,
`web/main.js` busca o texto desse arquivo via `fetch`, escreve ele no sistema de arquivos virtual
do Pyodide (`pyodide.FS.writeFile`) e importa ele de verdade (`import campo_minado`) — não é uma
reimplementação em JavaScript nem uma tradução, é literalmente o arquivo que o `pytest` testou
rodando dentro do navegador.

`web/ponte.py` faz só a tradução: recebe coordenada `(x, y)` do clique, chama `revelar` ou
`alternar_bandeira` da lógica pura, devolve o estado como uma string JSON (`json.dumps`), que o
JavaScript faz `JSON.parse` e usa pra desenhar o tabuleiro. Isso evita depender da conversão
automática de tipo complexo do Pyodide (tupla, frozenset) pro lado JS — só texto JSON simples
atravessando a fronteira.

## Testes

```bash
cd logica && pytest -v
```

14 testes: primeiro clique nunca é mina (rodado em 30 sementes diferentes), primeiro clique
sorteia as minas e muda a fase, revelar mina termina o jogo, revelar célula com 0 minas vizinhas
faz cascata, revelar célula sinalizada é ignorado, marcar/desmarcar bandeira, bandeira em célula
já revelada é ignorado, contagem de bandeiras restantes, vitória quando todas as células seguras
são reveladas, mover depois de derrota é ignorado, contagem de minas vizinhas bate com o cálculo
manual, reprodutibilidade com a mesma semente, e validação de número de minas inválido.

Testado manualmente também com Playwright headless (Chromium): 81 células renderizadas (9x9),
cascata revelando várias células de um clique só, alternar bandeira pelo botão de modo e pelo
clique direito, contador de bandeiras certo nos dois casos, "Novo jogo" resetando de verdade
(tabuleiro novo, sem nenhuma célula revelada), e uma partida jogada até o fim (perdendo de
propósito) confirmando que a tela de derrota aparece.

## Estrutura de arquivos

```
index.html                    shell da página, carrega o Pyodide e main.js
styles.css                     visual (tema clássico do Campo Minado, cinza)
logica/
  campo_minado.py               lógica pura (o arquivo que roda nos dois lados)
  test_campo_minado.py           suíte de testes (pytest)
web/
  ponte.py                        serialização JSON entre a lógica e o JS
  main.js                          DOM, eventos, bootstrap do Pyodide
vendor/pyodide/                 runtime do Pyodide vendorizado (~13MB)
```

## Deploy

Site estático puro: sobe `index.html`, `styles.css`, `logica/`, `web/` e `vendor/` direto em
qualquer hospedagem estática, sem build nenhum.

## O que é MVP de propósito

- **Tabuleiro 9x9 com 10 minas fixo**: preset "iniciante" clássico do gênero. Um jogo maior teria
  seletor de dificuldade (intermediário, avançado).
- **Sem cronômetro nem recorde salvo**: cada partida é isolada.
- **Sem som**: mesmo motivo dos outros jogos do portfólio.
