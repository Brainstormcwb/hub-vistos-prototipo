// Topo, texto que se dissolve, carrossel do blog e menu do celular. Vale para a home e o blog.
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const suave = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const reduzido = matchMedia('(prefers-reduced-motion: reduce)');

const escuras = [...document.querySelectorAll('[data-tema="escuro"]')];
// cada linha de texto some ao se aproximar do topo, para não brigar com a logo e o menu
const itens = [...document.querySelectorAll('.cidade .some > :not(.lista), .cidade .some .lista > li, .pais .some > :not(.lista), .pais .some .lista > li, .consular h2, .consular .some > p, .consular li, .consular .seta, .duvidas h2, .duvidas summary, .duvidas details p, .diario > h2')];
let quadro = 0;

function pintar() {
  quadro = 0;
  const claro = escuras.some((s) => { const r = s.getBoundingClientRect(); return r.top <= 44 && r.bottom > 44; });
  document.body.classList.toggle('topo-claro', claro);
  document.body.classList.toggle('rolou', scrollY > innerHeight * 0.9);
  marcarRota();
  const limite = document.querySelector('.topo').offsetHeight;
  const alturas = itens.map((el) => el.getBoundingClientRect().top);
  itens.forEach((el, i) => {
    const o = reduzido.matches ? 1 : suave(limite - 40, limite + 45, alturas[i]);
    el.style.opacity = o > 0.999 ? '' : o;
  });
}
// barra de destinos: aparece do primeiro texto de Nova York até o Vietnã e marca onde a pessoa está
const rota = document.querySelector('.rota');
const linksRota = rota ? [...rota.querySelectorAll('.rota-lista a')] : [];
const trechos = linksRota.map((a) => { const el = document.getElementById(a.dataset.alvo); return el.closest('.pais') || el.closest('.cidade'); });
const fecharRota = () => { rota?.classList.remove('aberta'); rota?.querySelector('.rota-atual').setAttribute('aria-expanded', 'false'); };
function marcarRota() {
  if (!rota) return;
  const vh = innerHeight;
  const visivel = trechos[0].getBoundingClientRect().top < -vh * 0.8 && trechos.at(-1).getBoundingClientRect().bottom > vh * 0.5;
  rota.classList.toggle('visivel', visivel);
  rota.inert = !visivel;
  if (!visivel) fecharRota();
  let k = 0;
  trechos.forEach((s, i) => { if (s.getBoundingClientRect().top <= vh * 0.5) k = i; });
  linksRota.forEach((a, i) => (i === k ? a.setAttribute('aria-current', 'location') : a.removeAttribute('aria-current')));
  rota.querySelector('.rota-num').textContent = `${k + 1}/${linksRota.length}`;
  rota.querySelector('.rota-nome').textContent = linksRota[k].textContent;
}
rota?.querySelector('.rota-atual').addEventListener('click', (e) => {
  const aberta = rota.classList.toggle('aberta');
  e.currentTarget.setAttribute('aria-expanded', String(aberta));
});
rota?.addEventListener('click', (e) => { if (e.target.closest('a')) fecharRota(); });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && rota?.classList.contains('aberta')) { fecharRota(); rota.querySelector('.rota-atual').focus(); } });

const atualizar = () => { if (!quadro) quadro = requestAnimationFrame(pintar); };
addEventListener('scroll', atualizar, { passive: true });
addEventListener('resize', atualizar, { passive: true });
pintar();

const menu = document.querySelector('.menu-movel');
menu?.addEventListener('click', (e) => { if (e.target.closest('a')) menu.open = false; });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && menu?.open) { menu.open = false; menu.querySelector('summary').focus(); } });

const carrossel = document.querySelector('.carrossel');
if (carrossel) {
  const trilho = carrossel.querySelector('.trilho');
  const cartoes = [...trilho.children];
  const legendas = [...carrossel.querySelectorAll('.legenda')];
  const pontos = [...carrossel.querySelectorAll('.pontos button')];
  let atual = -1;
  const marcar = (n) => {
    if (n === atual) return;
    atual = n;
    cartoes.forEach((c, i) => c.classList.toggle('ativo', i === n));
    legendas.forEach((c, i) => c.classList.toggle('ativo', i === n));
    pontos.forEach((c, i) => c.setAttribute('aria-current', String(i === n)));
  };
  const centro = (c) => c.offsetLeft - trilho.offsetLeft + c.offsetWidth / 2;
  const ir = (n, comportamento = 'smooth') => {
    trilho.scrollTo({ left: centro(cartoes[n]) - trilho.clientWidth / 2, behavior: reduzido.matches ? 'instant' : comportamento });
    marcar(n);
  };
  let fim = 0;
  trilho.addEventListener('scroll', () => {
    clearTimeout(fim);
    fim = setTimeout(() => {
      const meio = trilho.scrollLeft + trilho.clientWidth / 2;
      marcar(cartoes.reduce((m, c, i) => (Math.abs(centro(c) - meio) < Math.abs(centro(cartoes[m]) - meio) ? i : m), 0));
    }, 90);
  }, { passive: true });
  pontos.forEach((p, i) => p.addEventListener('click', () => ir(i)));
  cartoes.forEach((c, i) => {
    c.addEventListener('focus', () => ir(i));
    // clicar num cartão lateral o traz para o centro; no central, abre o artigo
    c.addEventListener('click', (e) => { if (i !== atual) { e.preventDefault(); ir(i); } });
  });
  trilho.classList.add('pronto');
  ir(Math.min(1, cartoes.length - 1), 'instant');
}

// formulário de contato: monta a mensagem e abre o WhatsApp, sem enviar nada para este site
document.querySelector('.contato')?.addEventListener('submit', (e) => {
  e.preventDefault();
  const f = e.currentTarget, d = new FormData(f);
  const nome = String(d.get('nome') || '').trim();
  if (!nome) { f.elements.nome.focus(); return; }
  const msg = String(d.get('msg') || '').trim();
  const texto = `Olá, meu nome é ${nome}. Assunto: ${d.get('assunto')}.${msg ? ' ' + msg : ''}`;
  window.open(`${f.dataset.whats}?text=${encodeURIComponent(texto)}`, '_blank', 'noopener');
});
