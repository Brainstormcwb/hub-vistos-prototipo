// Passagem pelas nuvens e abertura, portadas de referencia/motion-aprovado.js (protótipo aprovado).
// Cada elemento com data-nuvem ganha uma travessia ao chegar; "rótulo|nome|curiosidade" mostra o texto sobre as nuvens.

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const reduzido = matchMedia('(prefers-reduced-motion: reduce)');

const TEXTURA = 'cloud-wisp-organic.webp';
const peca = (x, y, flip) => `<img class="cloud-piece" src="${TEXTURA}" data-drift-x="${x}" data-drift-y="${y}" data-flip="${flip}" alt="">`;

const dive = document.createElement('div');
dive.className = 'cloud-dive';
dive.setAttribute('aria-hidden', 'true');
dive.innerHTML = `
  <div class="dive-rise"><img class="cloud-entry-piece" src="${TEXTURA}" alt=""><img class="cloud-entry-piece" src="${TEXTURA}" alt=""></div>
  <div class="dive-white"></div>
  <div class="cloud-depth dive-far" data-speed="0.45">${peca(-0.48, -0.22, 1)}${peca(0.52, -0.04, -1)}${peca(-0.05, 0.34, 1)}</div>
  <div class="cloud-depth dive-mid" data-speed="0.7">${peca(-0.64, -0.12, -1)}${peca(0.68, 0.18, 1)}</div>
  <div class="cloud-depth dive-near" data-speed="1">${peca(-0.85, -0.18, 1)}${peca(0.9, 0.2, -1)}</div>
  <div class="cloud-caption"><p class="cloud-caption-label"></p><p class="cloud-caption-country"></p><span class="cloud-caption-rule"></span><p class="cloud-caption-fato"></p></div>`;
document.body.append(dive);

const $ = (s) => dive.querySelector(s);
const branco = $('.dive-white'), subida = $('.dive-rise');
const longe = $('.dive-far'), meio = $('.dive-mid'), perto = $('.dive-near');
const legenda = $('.cloud-caption'), rotulo = $('.cloud-caption-label'), nome = $('.cloud-caption-country'), fato = $('.cloud-caption-fato');
const pecas = [...dive.querySelectorAll('.cloud-piece')];

const chegadas = [...document.querySelectorAll('[data-nuvem]')];
const fundos = [...new Set(chegadas.flatMap((el) => [el.previousElementSibling, el].map((s) => s?.querySelector(':scope > .fundo, :scope > .palco')).filter(Boolean)))];
const cidade = document.querySelector('.cidade');
const foto = cidade.querySelector('.foto'), vapor = cidade.querySelector('.vapor'), fundoCidade = cidade.querySelector('.fundo');
const progresso = new WeakMap();
let quadro = 0, ultimo = performance.now();

const docTop = (el) => el.getBoundingClientRect().top + scrollY;
const telas = () => (innerWidth <= 760 ? 3.2 : 3.6);

// ---- roda mais lenta, só dentro das travessias e só no computador ----
let rodaQuadro = 0, alvoRoda = null, posRoda = 0, aplicado = 0, tempoRoda = 0;

function pararRoda() {
  if (rodaQuadro) cancelAnimationFrame(rodaQuadro);
  rodaQuadro = 0;
  alvoRoda = null;
}

function fator(posicao) {
  if (reduzido.matches || innerWidth <= 760) return 1;
  for (const el of chegadas) {
    const p = (posicao - (docTop(el) - innerHeight * 1.5)) / (innerHeight * 3.6);
    if (p < -0.08 || p > 1.04) continue;
    if (p < 0) return 1 - smooth(-0.08, 0, p) * 0.66;
    if (p < 0.22) return 0.34;
    if (p < 0.5) return 0.34 + smooth(0.22, 0.32, p) * 0.2;
    if (p < 0.95) return 0.38;
    return 0.38 + smooth(0.95, 1.04, p) * 0.62;
  }
  return 1;
}

function controleRolavel(evento, delta) {
  for (const no of evento.composedPath()) {
    if (!(no instanceof Element) || no === document.body) break;
    if (no.matches('input,textarea,select,[contenteditable="true"]')) return true;
    const estilo = getComputedStyle(no);
    if (!/(auto|scroll)/.test(estilo.overflowY) || no.scrollHeight <= no.clientHeight + 2) continue;
    if ((delta < 0 && no.scrollTop > 0) || (delta > 0 && no.scrollTop + no.clientHeight < no.scrollHeight - 1)) return true;
  }
  return false;
}

function passoRoda(agora) {
  rodaQuadro = 0;
  if (alvoRoda === null) return;
  const dt = clamp(agora - tempoRoda, 1, 40);
  tempoRoda = agora;
  const falta = alvoRoda - posRoda;
  if (Math.abs(falta) < 0.7) {
    scrollTo({ top: alvoRoda, behavior: 'instant' });
    aplicado = scrollY;
    alvoRoda = null;
    return;
  }
  const alfa = 1 - Math.exp(-dt / 240);
  const velocidade = innerHeight * (fator(posRoda) <= 0.36 ? 0.32 : 0.58);
  posRoda += clamp(falta * alfa, (-velocidade * dt) / 1000, (velocidade * dt) / 1000);
  scrollTo({ top: posRoda, behavior: 'instant' });
  aplicado = scrollY;
  rodaQuadro = requestAnimationFrame(passoRoda);
}

addEventListener('wheel', (e) => {
  if (reduzido.matches || !e.cancelable || e.ctrlKey || e.metaKey || e.altKey || e.shiftKey
    || Math.abs(e.deltaX) > Math.abs(e.deltaY)) { pararRoda(); return; }
  let delta = e.deltaY;
  if (e.deltaMode === 1) delta *= 18;
  else if (e.deltaMode === 2) delta *= innerHeight;
  if (!delta || controleRolavel(e, delta)) { pararRoda(); return; }
  const posicao = alvoRoda ?? scrollY;
  const adiante = posicao + clamp(delta, -innerHeight * 0.35, innerHeight * 0.35);
  const f = Math.min(fator(posicao), fator(adiante));
  if (f >= 0.999) { pararRoda(); return; }
  e.preventDefault();
  if (alvoRoda === null) { posRoda = aplicado = alvoRoda = scrollY; }
  if (Math.sign(delta) !== Math.sign(alvoRoda - posRoda) && Math.abs(alvoRoda - posRoda) > 1) alvoRoda = posRoda;
  const maximo = Math.max(0, document.documentElement.scrollHeight - innerHeight);
  alvoRoda = clamp(alvoRoda + clamp(delta, -innerHeight, innerHeight) * f, 0, maximo);
  alvoRoda = clamp(alvoRoda, Math.max(0, scrollY - innerHeight * 0.44), Math.min(maximo, scrollY + innerHeight * 0.44));
  if (!rodaQuadro) { tempoRoda = performance.now(); rodaQuadro = requestAnimationFrame(passoRoda); }
}, { passive: false });
addEventListener('touchstart', pararRoda, { passive: true });
addEventListener('pointerdown', pararRoda, { passive: true });
addEventListener('blur', pararRoda);
addEventListener('keydown', (e) => {
  if (['ArrowUp', 'ArrowDown', 'PageUp', 'PageDown', 'Home', 'End', ' ', 'Escape', 'Enter'].includes(e.key)) pararRoda();
});
addEventListener('scroll', () => { if (alvoRoda !== null && Math.abs(scrollY - aplicado) > 4) pararRoda(); }, { passive: true });

// ---- desenho ----
// paisagem que se aproxima e texto do país que só aparece depois das nuvens
function assentar(el, t) {
  const img = el.querySelector('.paisagem');
  if (!img) return;
  const texto = el.querySelector('.capitulo-texto');
  if (t === null) {
    img.removeAttribute('style');
    texto.removeAttribute('style');
    texto.inert = false;
    return;
  }
  const chega = smooth(0, 1, t), assenta = smooth(0.45, 0.96, t), lido = smooth(0.46, 0.58, t);
  const compacto = innerWidth <= 760;
  const x = Number(el.dataset.lado) * (1 - chega) * (compacto ? 9 : 24);
  img.style.transform = `translate(${x}px,${32 * (1 - assenta) - 8 * assenta}px) scale(${1.025 + assenta * (compacto ? 0.13 : 0.24)})`;
  texto.style.opacity = lido;
  texto.style.transform = `translateY(${(1 - assenta) * 22}px)`;
  texto.inert = lido < 0.08;
}

function pintar(direto = false) {
  quadro = 0;
  const agora = performance.now();
  const amortecimento = 1 - Math.exp(-clamp(agora - ultimo, 1, 64) / 180);
  ultimo = agora;
  const ativo = !reduzido.matches;
  document.documentElement.classList.toggle('com-nuvens', ativo);
  const vh = innerHeight, compacto = innerWidth <= 760;
  let pendente = false;

  // aproximação lenta de Nova York enquanto os textos passam
  const p = clamp((scrollY - docTop(cidade)) / Math.max(1, cidade.offsetHeight - fundoCidade.offsetHeight));
  if (ativo) {
    const d = smooth(0, 1, p);
    foto.style.transform = `translate(${-d * (compacto ? 18 : 60)}px,${d * (compacto ? 14 : 30)}px) scale(${1 + d * (compacto ? 0.22 : 0.42)})`;
    vapor.style.transform = `translate(${p * 95}px,${p * 60}px) scale(${1 + p * 0.5})`;
  } else {
    foto.removeAttribute('style');
    vapor.removeAttribute('style');
  }

  // travessia
  let t = -1, alvoLegenda = '';
  for (const el of chegadas) {
    const topo = el.getBoundingClientRect().top;
    const alvo = (vh * 1.5 - topo) / (vh * telas());
    if (!ativo || alvo <= 0) { progresso.delete(el); assentar(el, null); continue; }
    const limite = clamp(alvo);
    const anterior = progresso.get(el) ?? limite;
    const suavizado = direto ? limite : anterior + (limite - anterior) * amortecimento;
    let atual = clamp(suavizado, limite - 0.07, limite + 0.07);
    if (Math.abs(limite - atual) < 0.0002) atual = limite;
    progresso.set(el, atual);
    if (atual !== limite) pendente = true;
    assentar(el, atual);
    if (atual > 0 && atual < 1 && t < 0) { t = atual; alvoLegenda = el.dataset.nuvem; }
  }

  // na troca de seção as duas paisagens ficam paradas na tela: a que sai continua no lugar
  // e a que chega só aparece quando as nuvens já cobriram tudo
  const fixos = new Map();
  for (const el of chegadas) {
    const antes = el.previousElementSibling?.querySelector(':scope > .fundo, :scope > .palco');
    const depois = el.querySelector(':scope > .fundo, :scope > .palco');
    const topo = el.getBoundingClientRect().top;
    const trocando = ativo && topo > 0 && topo < vh;
    el.style.backgroundColor = trocando ? 'transparent' : '';
    if (!trocando) continue;
    if (antes) fixos.set(antes, { y: Math.max(0, antes.offsetHeight - topo), visivel: true });
    if (depois) fixos.set(depois, { y: -topo, visivel: (progresso.get(el) ?? 0) >= 0.22 });
  }
  for (const f of fundos) {
    const c = fixos.get(f);
    f.style.transform = c ? `translateY(${c.y}px)` : '';
    f.style.visibility = !c || c.visivel ? '' : 'hidden';
  }

  if (t < 0) {
    dive.style.visibility = 'hidden';
  } else {
    const textura = smooth(0.08, 0.22, t);
    const dispersao = smooth(0.46, 1, t);
    dive.style.visibility = 'visible';
    branco.style.opacity = smooth(0.11, 0.22, t) * (1 - smooth(0.47, 0.72, t));
    const sobe = smooth(0, 0.2, t);
    subida.style.opacity = smooth(0, 0.025, t) * (1 - smooth(0.22, 0.32, t));
    subida.style.transform = `translateY(${(1 - sobe) * vh * 1.05 - sobe * vh * 0.35}px)`;
    const [r = '', n = '', c = ''] = alvoLegenda.split('|');
    if (nome.textContent !== n || fato.textContent !== c) { rotulo.textContent = r; nome.textContent = n; fato.textContent = c; }
    legenda.style.opacity = !n ? 0 : smooth(0.24, 0.3, t) * (1 - smooth(0.42, 0.49, t));
    legenda.style.transform = `translateY(${(1 - smooth(0.24, 0.34, t)) * 18}px)`;
    longe.style.opacity = textura * (1 - smooth(0.5, 0.91, t));
    meio.style.opacity = textura * 0.65 * (1 - smooth(0.56, 0.96, t));
    perto.style.opacity = textura * 0.3 * (1 - smooth(0.62, 1, t));
    const f = smooth(0, 1, t);
    longe.style.transform = `translate(${-f * 12}px,${-vh * f * 0.08}px) scale(${1 + f * 0.18})`;
    meio.style.transform = `translate(${f * 35}px,${vh * (0.12 - f * 0.34)}px) scale(${1.08 + f * 0.5})`;
    perto.style.transform = `translate(${-f * 70}px,${vh * (0.42 - f * 0.75)}px) scale(${1.18 + f * 1.05})`;
    for (const el of pecas) {
      const v = Number(el.parentElement.dataset.speed);
      const x = Number(el.dataset.driftX) * innerWidth * dispersao * v;
      const y = Number(el.dataset.driftY) * vh * dispersao * v;
      el.style.transform = `translate(${x}px,${y}px) scaleX(${el.dataset.flip})`;
    }
  }
  if (pendente && !quadro) quadro = requestAnimationFrame(() => pintar());
}

const atualizar = () => { if (!quadro) quadro = requestAnimationFrame(() => pintar()); };
const medir = () => { pararRoda(); if (quadro) cancelAnimationFrame(quadro); pintar(true); };
addEventListener('scroll', atualizar, { passive: true });
addEventListener('resize', medir, { passive: true });
reduzido.addEventListener('change', medir);
addEventListener('load', medir);
medir();
