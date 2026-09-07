// Camada de interface: carrega o Pyodide, injeta os dois arquivos Python
// (logica/campo_minado.py e web/ponte.py) no sistema de arquivos virtual do
// Pyodide, importa a ponte e chama as funções dela a cada clique. Nenhuma
// regra de jogo mora aqui, só DOM e tradução de evento.

const LARGURA = 9;
const ALTURA = 9;
const NUM_MINAS = 10;

let ponte = null;
let modoBandeira = false;

const elTabuleiro = document.getElementById('tabuleiro');
const elBandeiras = document.getElementById('bandeiras');
const elMensagem = document.getElementById('mensagem');
const elBtnModo = document.getElementById('btn-modo');
const elBtnNovoJogo = document.getElementById('btn-novo-jogo');

function textoDaCelula(estado, x, y) {
  const chave = `${x},${y}`;
  const revelada = estado.reveladas.some(([cx, cy]) => cx === x && cy === y);
  const sinalizada = estado.sinalizadas.some(([cx, cy]) => cx === x && cy === y);
  const mina = estado.minasVisiveis.some(([cx, cy]) => cx === x && cy === y);

  if (mina) return { texto: '💣', classe: 'celula revelada mina' };
  if (revelada) {
    const numero = estado.numeros[chave] ?? 0;
    return { texto: numero > 0 ? String(numero) : '', classe: `celula revelada numero-${numero}` };
  }
  if (sinalizada) return { texto: '🚩', classe: 'celula oculta' };
  return { texto: '', classe: 'celula oculta' };
}

function renderizar(estado) {
  elTabuleiro.innerHTML = '';
  elTabuleiro.style.gridTemplateColumns = `repeat(${estado.largura}, var(--celula))`;

  for (let y = 0; y < estado.altura; y++) {
    for (let x = 0; x < estado.largura; x++) {
      const { texto, classe } = textoDaCelula(estado, x, y);
      const div = document.createElement('div');
      div.className = classe;
      div.textContent = texto;
      div.addEventListener('click', () => aoClicarCelula(x, y));
      div.addEventListener('contextmenu', (evento) => {
        evento.preventDefault();
        aoSinalizarCelula(x, y);
      });
      elTabuleiro.appendChild(div);
    }
  }

  elBandeiras.textContent = `🚩 ${estado.bandeirasRestantes}`;

  if (estado.fase === 'vitoria') {
    elMensagem.textContent = 'Você limpou o campo! 🎉';
    elMensagem.hidden = false;
  } else if (estado.fase === 'derrota') {
    elMensagem.textContent = 'Bum! 💥 Era mina.';
    elMensagem.hidden = false;
  } else {
    elMensagem.hidden = true;
  }
}

function aoClicarCelula(x, y) {
  if (modoBandeira) {
    aoSinalizarCelula(x, y);
    return;
  }
  const resultado = JSON.parse(ponte.revelar_celula(x, y));
  renderizar(resultado);
}

function aoSinalizarCelula(x, y) {
  const resultado = JSON.parse(ponte.alternar_bandeira_celula(x, y));
  renderizar(resultado);
}

function novoJogo() {
  const semente = Date.now();
  const resultado = JSON.parse(ponte.iniciar_novo_jogo(LARGURA, ALTURA, NUM_MINAS, semente));
  renderizar(resultado);
}

elBtnModo.addEventListener('click', () => {
  modoBandeira = !modoBandeira;
  elBtnModo.textContent = modoBandeira ? '🚩 Modo: Bandeira' : '👆 Modo: Revelar';
  elBtnModo.classList.toggle('ativo', modoBandeira);
});

elBtnNovoJogo.addEventListener('click', novoJogo);

async function iniciar() {
  const pyodide = await loadPyodide({ indexURL: 'vendor/pyodide/' });

  const [textoLogica, textoPonte] = await Promise.all([
    fetch('logica/campo_minado.py').then((r) => r.text()),
    fetch('web/ponte.py').then((r) => r.text()),
  ]);

  pyodide.FS.writeFile('/campo_minado.py', textoLogica);
  pyodide.FS.writeFile('/ponte.py', textoPonte);
  pyodide.runPython('import sys\nsys.path.insert(0, "/")\nimport ponte');

  ponte = pyodide.globals.get('ponte');
  novoJogo();
}

iniciar().catch((erro) => {
  console.error(erro);
  elMensagem.textContent = 'Erro ao carregar o Python: ' + erro;
  elMensagem.hidden = false;
});
