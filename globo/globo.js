// Globo do fim da página: Terra em tons da marca, camada de nuvens sobre a esfera e rotas saindo de Curitiba.
// three.js só é baixado quando o visitante se aproxima desta seção.
let THREE;

const CURITIBA = { nome: 'Curitiba', lat: -25.43, lon: -49.27 };
const DESTINOS = [
  { nome: 'Estados Unidos', lat: 40.71, lon: -74.01 },
  { nome: 'México', lat: 19.43, lon: -99.13 },
  { nome: 'Canadá', lat: 49.28, lon: -123.12 },
  { nome: 'Austrália', lat: -33.87, lon: 151.21 },
  { nome: 'Taiwan', lat: 25.03, lon: 121.56 },
  { nome: 'Vietnã', lat: 21.03, lon: 105.85 },
];
// para onde o globo se vira ao longo da rolagem: uma volta só, sempre para oeste
const VISTAS = [
  { lat: -66, lon: -52 },
  { lat: -10, lon: -78 },
  { lat: -26, lon: -100 },
  { lat: 0, lon: -120 },
  { lat: -72, lon: -208 },
  { lat: -20, lon: -240 },
  { lat: -24, lon: -254 },
];

// rotas que surgem enquanto a pessoa rola ou arrasta: os destinos principais da Hub em amarelo, os outros em verde-água claro
const MUNDO = [
  ['Estados Unidos', 40.71, -74.01, 1], ['Canadá', 43.65, -79.38, 1], ['México', 19.43, -99.13, 1],
  ['Austrália', -33.87, 151.21, 1], ['Taiwan', 25.03, 121.56, 1], ['Vietnã', 21.03, 105.85, 1],
  ['Reino Unido', 51.51, -0.13], ['França', 48.86, 2.35], ['Portugal', 38.72, -9.14], ['Espanha', 40.42, -3.7],
  ['Itália', 41.9, 12.5], ['Alemanha', 52.52, 13.4], ['Irlanda', 53.35, -6.26], ['Holanda', 52.37, 4.9],
  ['Suíça', 46.95, 7.45], ['Japão', 35.68, 139.69], ['Coreia do Sul', 37.57, 126.98], ['China', 39.9, 116.4],
  ['Índia', 28.61, 77.21], ['Emirados Árabes', 25.2, 55.27], ['Turquia', 41.01, 28.98], ['Egito', 30.04, 31.24],
  ['África do Sul', -33.92, 18.42], ['Marrocos', 34.02, -6.84], ['Argentina', -34.6, -58.38], ['Chile', -33.45, -70.67],
  ['Peru', -12.05, -77.04], ['Colômbia', 4.71, -74.07], ['Nova Zelândia', -36.85, 174.76], ['Tailândia', 13.76, 100.5],
  ['Singapura', 1.35, 103.82],
].map(([nome, lat, lon, hub]) => ({ nome, lat, lon, hub: !!hub }));

const secao = document.querySelector('.globo');
const palco = secao?.querySelector('.palco');
const semMovimento = matchMedia('(prefers-reduced-motion: reduce)').matches;
const aparelhoFraco = (navigator.deviceMemory ?? 8) <= 2;

if (secao && !semMovimento && !aparelhoFraco) {
  document.documentElement.classList.add('com3d');
  const desistir = (e) => { document.documentElement.classList.remove('com3d'); console.warn('Globo 3D indisponível:', e); };
  const vigia = new IntersectionObserver(([entrada]) => {
    if (!entrada.isIntersecting) return;
    vigia.disconnect();
    iniciar().catch(desistir);
  }, { rootMargin: '150% 0px' });
  vigia.observe(secao);
}

const rad = (g) => (g * Math.PI) / 180;
const suave = (a, b, x) => THREE.MathUtils.smoothstep(x, a, b);

function vetor(lat, lon, r = 1) {
  return new THREE.Vector3(
    r * Math.cos(rad(lat)) * Math.sin(rad(lon)),
    r * Math.sin(rad(lat)),
    r * Math.cos(rad(lat)) * Math.cos(rad(lon)),
  );
}

function naRota(a, b, t) {
  const ang = a.angleTo(b);
  const s = Math.sin(ang);
  return a.clone().multiplyScalar(Math.sin((1 - t) * ang) / s).addScaledVector(b, Math.sin(t * ang) / s);
}

// mapa dos continentes desenhado na hora, em projeção cilíndrica
async function mapa() {
  const geo = await (await fetch('data/ne_110m_land.geojson')).json();
  const L = 2048, A = 1024;
  const tela = Object.assign(document.createElement('canvas'), { width: L, height: A });
  const c = tela.getContext('2d');
  c.fillStyle = '#000';
  c.fillRect(0, 0, L, A);
  c.fillStyle = '#fff';
  for (const { geometry: g } of geo.features) {
    for (const aneis of g.type === 'MultiPolygon' ? g.coordinates : [g.coordinates]) {
      c.beginPath();
      for (const anel of aneis) {
        anel.forEach(([lon, lat], i) => c[i ? 'lineTo' : 'moveTo'](((lon + 180) / 360) * L, ((90 - lat) / 180) * A));
        c.closePath();
      }
      c.fill('evenodd');
    }
  }
  return { dados: c.getImageData(0, 0, L, A).data, L, A };
}

const RUIDO = `
float h(vec3 p){ p = fract(p*.3183099 + .1); p *= 17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float ruido(vec3 x){ vec3 i = floor(x), f = fract(x); f = f*f*(3.-2.*f);
  return mix(mix(mix(h(i), h(i+vec3(1,0,0)), f.x), mix(h(i+vec3(0,1,0)), h(i+vec3(1,1,0)), f.x), f.y),
             mix(mix(h(i+vec3(0,0,1)), h(i+vec3(1,0,1)), f.x), mix(h(i+vec3(0,1,1)), h(i+vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p){ float v = 0., a = .5; for (int i = 0; i < 5; i++) { v += a*ruido(p); p *= 2.07; a *= .5; } return v; }
`;

const VERTICE = `varying vec3 p; varying vec3 n; varying vec3 olho; varying vec2 vUv;
void main(){ p = position; vUv = uv; n = normalize(normalMatrix*normal);
  vec4 mv = modelViewMatrix*vec4(position,1.); olho = -mv.xyz;
  gl_Position = projectionMatrix*mv; }`;

// borda calculada pela direção real do olhar, porque a câmera está deslocada
const LUZ = `float luz = clamp(dot(n, normalize(vec3(-.55,.65,.52))), 0., 1.);
  float borda = pow(1. - clamp(dot(n, normalize(olho)), 0., 1.), 3.);`;

async function iniciar() {
  THREE = await import('three');
  const canvas = palco.querySelector('canvas');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));

  const cena = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 50);
  const globo = new THREE.Group();
  cena.add(globo);

  // oceano liso e, por cima, os continentes em pontos
  const terra = new THREE.Mesh(
    new THREE.SphereGeometry(1, 128, 90),
    new THREE.ShaderMaterial({
      vertexShader: VERTICE,
      fragmentShader: `varying vec3 p; varying vec3 n; varying vec3 olho; varying vec2 vUv; ${RUIDO}
      void main(){ ${LUZ}
        vec3 mar = vec3(.030,.095,.140) + .02*fbm(p*5.);
        vec3 c = mar * (.5 + .9*luz) + vec3(.16,.40,.46)*borda*.12*luz;
        gl_FragColor = vec4(c, 1.); }`,
    }),
  );
  globo.add(terra);

  const { dados, L, A } = await mapa();
  const pos = [];
  const N = 70000, ouro = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < N; i++) {
    const y = 1 - (2 * (i + 0.5)) / N, r = Math.sqrt(1 - y * y), f = ouro * i;
    const lat = Math.asin(y), lon = Math.atan2(Math.sin(f) * r, Math.cos(f) * r);
    const px = Math.min(L - 1, Math.floor(((lon * 180) / Math.PI + 180) / 360 * L));
    const py = Math.min(A - 1, Math.floor((90 - (lat * 180) / Math.PI) / 180 * A));
    if (dados[(py * L + px) * 4] > 127) pos.push(r * Math.sin(lon), y, r * Math.cos(lon));
  }
  const geoPontos = new THREE.BufferGeometry();
  geoPontos.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  const pontos = new THREE.Points(geoPontos, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { escala: { value: 1 } },
    vertexShader: `uniform float escala; varying vec3 n; varying vec3 olho;
      void main(){ n = normalize(normalMatrix*position); vec4 mv = modelViewMatrix*vec4(position*1.004,1.); olho = -mv.xyz;
        gl_PointSize = escala; gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `varying vec3 n; varying vec3 olho; void main(){
      float v = dot(n, normalize(olho)); if (v < .02) discard;
      float luz = clamp(dot(n, normalize(vec3(-.55,.65,.52))), 0., 1.);
      vec2 q = gl_PointCoord - .5; float d = smoothstep(.5, .3, length(q));
      gl_FragColor = vec4(mix(vec3(.30,.55,.58), vec3(.80,.95,.90), luz), d*(.55 + .45*luz)*smoothstep(.02,.25,v)); }`,
  }));
  globo.add(pontos);

  // nuvens presas à esfera, acompanhando a curvatura e a luz
  const nuvens = new THREE.Mesh(
    new THREE.SphereGeometry(1.012, 160, 110),
    new THREE.ShaderMaterial({
      transparent: true, depthWrite: false,
      vertexShader: VERTICE,
      fragmentShader: `varying vec3 p; varying vec3 n; varying vec3 olho; ${RUIDO}
      void main(){ ${LUZ}
        vec3 q = p*3.1;
        vec3 torce = vec3(fbm(q+1.7), fbm(q+9.2), fbm(q+4.4));
        float d = fbm(q*vec3(1.,2.1,1.) + torce*2.3);
        float fio = fbm(q*7. + torce*3.);
        float a = smoothstep(.47,.74, d)*(.30 + .70*smoothstep(.32,.68,fio));
        vec3 c = mix(vec3(.20,.34,.38), vec3(.93,.96,.95), clamp(luz*1.15 + borda*.4, 0., 1.));
        gl_FragColor = vec4(c, a*.30); }`,
    }),
  );
  globo.add(nuvens);

  // halo da atmosfera
  cena.add(new THREE.Mesh(
    new THREE.SphereGeometry(1.06, 128, 90),
    new THREE.ShaderMaterial({
      side: THREE.BackSide, transparent: true, depthWrite: false,
      vertexShader: VERTICE,
      fragmentShader: `varying vec3 n; varying vec3 olho; void main(){
        float i = pow(clamp(-dot(n, normalize(olho))*2.3, 0., 1.), 2.6);
        gl_FragColor = vec4(.55,.80,.82, i*.22); }`,
    }),
  ));

  const origem = vetor(CURITIBA.lat, CURITIBA.lon);
  const matSol = new THREE.MeshBasicMaterial({ color: 0xfdba3d });
  const bolinha = new THREE.SphereGeometry(0.0085, 16, 12);
  const marcador = (v) => {
    const m = new THREE.Mesh(bolinha, matSol);
    m.position.copy(v).multiplyScalar(1.018);
    globo.add(m);
    return m;
  };
  marcador(origem);

  const SEG = 180, LADOS = 6;
  const rotas = DESTINOS.map((d) => {
    const fim = vetor(d.lat, d.lon);
    const alto = 0.04 + 0.16 * (origem.angleTo(fim) / Math.PI);
    const ponto = (t) => naRota(origem, fim, t).multiplyScalar(1.018 + alto * Math.sin(Math.PI * t));
    const curva = new THREE.CatmullRomCurve3(Array.from({ length: 65 }, (_, i) => ponto(i / 64)));
    const tubo = new THREE.Mesh(new THREE.TubeGeometry(curva, SEG, 0.0022, LADOS), matSol);
    const chegada = marcador(fim);
    globo.add(tubo);
    return { tubo, chegada };
  });

  const caixa = palco.querySelector('.rotulos');
  const chamada = palco.querySelector('.chamada-final');
  const voos = [];
  const pontoVoo = new THREE.Vector3();

  // procura um destino que esteja de frente e abaixo do formulário, e lança a rota até ele
  function novoVoo(agora) {
    // fora do retângulo do formulário (dos lados dele vale) e abaixo do menu
    const caixaP = palco.getBoundingClientRect(), f = chamada.getBoundingClientRect();
    const fx1 = f.left - caixaP.left - 24, fx2 = f.right - caixaP.left + 24, fy2 = f.bottom - caixaP.top + 24;
    const candidatos = MUNDO.filter((d) => !voos.some((o) => o.d === d)).sort(() => Math.random() - 0.5);
    for (const d of candidatos) {
      pontoVoo.copy(vetor(d.lat, d.lon, 1.02)).applyMatrix4(globo.matrixWorld);
      const frente = pontoVoo.clone().normalize().dot(camera.position.clone().sub(pontoVoo).normalize());
      pontoVoo.project(camera);
      const x = ((pontoVoo.x + 1) / 2) * largura, y = ((1 - pontoVoo.y) / 2) * altura;
      const naFrenteDoForm = x > fx1 && x < fx2 && y < fy2;
      if (frente < 0.2 || naFrenteDoForm || y < altura * 0.14 || y > altura * 0.94 || x < largura * 0.06 || x > largura * 0.86) continue;
      const fim = vetor(d.lat, d.lon);
      const alto = 0.03 + 0.15 * (origem.angleTo(fim) / Math.PI);
      const curva = new THREE.CatmullRomCurve3(Array.from({ length: 49 }, (_, i) => naRota(origem, fim, i / 48).multiplyScalar(1.016 + alto * Math.sin((Math.PI * i) / 48))));
      const mat = new THREE.MeshBasicMaterial({ color: d.hub ? 0xfdba3d : 0x9fdcd8, transparent: true });
      const tubo = new THREE.Mesh(new THREE.TubeGeometry(curva, 120, d.hub ? 0.0024 : 0.0017, LADOS), mat);
      tubo.geometry.setDrawRange(0, 0);
      globo.add(tubo);
      const el = document.createElement('span');
      el.className = 'pino' + (d.hub ? ' hub' : '');
      el.innerHTML = '<i></i><b></b>';
      el.querySelector('b').textContent = d.nome;
      caixa.append(el);
      voos.push({ d, tubo, mat, el, v: vetor(d.lat, d.lon, 1.02), nasce: agora });
      return true;
    }
    return false;
  }

  function atualizarVoos(agora) {
    for (let i = voos.length - 1; i >= 0; i--) {
      const o = voos[i];
      const idade = (agora - o.nasce) / 1000;
      o.tubo.geometry.setDrawRange(0, Math.floor(120 * suave(0, 1.3, idade)) * LADOS * 6);
      const some = 1 - suave(3.8, 4.6, idade);
      o.mat.opacity = some;
      const chegou = idade > 1.3;
      o.el.classList.toggle('chegou', chegou);
      pontoVoo.copy(o.v).applyMatrix4(globo.matrixWorld);
      const frente = pontoVoo.clone().normalize().dot(camera.position.clone().sub(pontoVoo).normalize());
      pontoVoo.project(camera);
      o.el.style.opacity = chegou ? some * suave(0.05, 0.25, frente) : 0;
      o.el.style.transform = `translate(${((pontoVoo.x + 1) / 2) * largura}px, ${((1 - pontoVoo.y) / 2) * altura}px) translate(-4px, -50%)`;
      if (idade > 4.7) {
        globo.remove(o.tubo); o.tubo.geometry.dispose(); o.mat.dispose(); o.el.remove();
        voos.splice(i, 1);
      }
    }
  }
  const rotulos = [CURITIBA, ...DESTINOS].map((c) => {
    const el = document.createElement('span');
    el.className = 'rotulo';
    el.textContent = c.nome;
    caixa.append(el);
    return { el, v: vetor(c.lat, c.lon, 1.02) };
  });

  let largura = 0, altura = 0;
  function ajustar() {
    largura = palco.clientWidth;
    altura = palco.clientHeight;
    renderer.setSize(largura, altura, false);
    camera.aspect = largura / altura;
    // horizonte grande na metade de baixo, com o texto no alto
    const raio = Math.min(altura * 0.8, largura * 0.95);
    const centro = Math.max(altura * 0.55, chamada.offsetTop + chamada.offsetHeight + 30) + raio;
    camera.position.z = (altura / 2) / (raio * Math.tan(rad(camera.fov / 2)));
    pontos.material.uniforms.escala.value = Math.max(1.6, raio * 0.0062 * renderer.getPixelRatio());
    camera.setViewOffset(largura, altura, 0, altura / 2 - centro, largura, altura);
  }

  const alvo = () => Math.min(1, Math.max(0, -secao.getBoundingClientRect().top / Math.max(1, secao.offsetHeight - palco.offsetHeight)));
  const v = new THREE.Vector3();

  function desenhar(p, tempo) {
    const s = Math.min(VISTAS.length - 1.0001, p * (VISTAS.length - 1) / 0.9);
    const i = Math.floor(s);
    const k = suave(0, 1, s - i);
    const a = VISTAS[i], b = VISTAS[i + 1];
    globo.rotation.set(rad(THREE.MathUtils.lerp(a.lat, b.lat, k)) + giro.y, -rad(THREE.MathUtils.lerp(a.lon, b.lon, k)) + giro.x, 0);
    nuvens.rotation.y = tempo * 0.000012;
    camera.updateMatrixWorld();
    globo.updateMatrixWorld();

    rotas.forEach((r, n) => {
      const traco = suave(n - 0.1, n + 0.9, s);
      r.tubo.geometry.setDrawRange(0, Math.floor(SEG * traco) * LADOS * 6);
      r.chegada.visible = traco > 0.97;
    });

    const atual = Math.min(DESTINOS.length, Math.max(0, Math.round(s)));
    rotulos.forEach((r, n) => {
      v.copy(r.v).applyMatrix4(globo.matrixWorld);
      const frente = v.dot(camera.position.clone().sub(v).normalize());
      v.project(camera);
      const y = ((1 - v.y) / 2) * altura;
      const mostrar = (n === 0 && s < 1.4) || (n > 0 && n === atual);
      r.el.style.opacity = mostrar ? suave(0.05, 0.3, frente) * suave(chamada.offsetTop + chamada.offsetHeight, chamada.offsetTop + chamada.offsetHeight + 40, y) : 0;
      r.el.style.transform = `translate(${((v.x + 1) / 2) * largura}px, ${y}px) translate(-50%, ${n === 0 ? '8px' : 'calc(-100% - 8px)'})`;
    });

    atualizarVoos(tempo);
    renderer.render(cena, camera);
  }

  // clique e arrasta: gira o globo por cima do giro da rolagem; ao soltar, ele desliza um pouco
  // e, depois de um tempo parado, volta sozinho para a rota que a rolagem está mostrando
  const giro = { x: 0, y: 0, vx: 0, vy: 0, arrastando: false, ultimo: 0, px: 0, py: 0 };
  canvas.addEventListener('pointerdown', (e) => {
    giro.arrastando = true; giro.px = e.clientX; giro.py = e.clientY; giro.vx = giro.vy = 0;
    canvas.setPointerCapture(e.pointerId);
    canvas.classList.add('arrastando');
  });
  canvas.addEventListener('pointermove', (e) => {
    if (!giro.arrastando) return;
    const escala = 2.4 / Math.max(300, palco.clientHeight);
    const dx = (e.clientX - giro.px) * escala, dy = (e.clientY - giro.py) * escala;
    giro.px = e.clientX; giro.py = e.clientY;
    giro.x += dx; giro.y = THREE.MathUtils.clamp(giro.y + dy, -0.6, 0.6);
    giro.vx = dx * 60; giro.vy = dy * 60;
    giro.ultimo = performance.now();
  });
  const soltar = () => { giro.arrastando = false; giro.ultimo = performance.now(); canvas.classList.remove('arrastando'); };
  canvas.addEventListener('pointerup', soltar);
  canvas.addEventListener('pointercancel', soltar);

  let p = alvo(), antes = 0, mexeu = -1e9, ultimoVoo = 0;
  function quadro(agora) {
    const dt = Math.min(0.1, (agora - antes) / 1000);
    antes = agora;
    p += (alvo() - p) * (1 - Math.exp(-dt * 3.2));
    if (!giro.arrastando) {
      giro.x += giro.vx * dt; giro.y = THREE.MathUtils.clamp(giro.y + giro.vy * dt, -0.6, 0.6);
      const freio = Math.exp(-dt * 3);
      giro.vx *= freio; giro.vy *= freio;
      if (agora - giro.ultimo > 2500) {
        const volta = 1 - Math.exp(-dt * 1.2);
        giro.x -= giro.x * volta; giro.y -= giro.y * volta;
      }
    }
    desenhar(p, agora);
    // enquanto a pessoa rola ou arrasta, sai uma rota nova a cada ~0,7 s, no máximo 4 na tela
    if (giro.arrastando || Math.abs(alvo() - p) > 0.0008 || Math.hypot(giro.vx, giro.vy) > 0.05) mexeu = agora;
    if (agora - mexeu < 500 && agora - ultimoVoo > 700 && voos.length < 4) ultimoVoo = novoVoo(agora) ? agora : agora - 450;
  }

  new ResizeObserver(() => { ajustar(); desenhar(p, performance.now()); }).observe(palco);
  ajustar();
  desenhar(p, 0);
  new IntersectionObserver(([e]) => renderer.setAnimationLoop(e.isIntersecting ? quadro : null)).observe(secao);

  canvas.addEventListener('webglcontextlost', () => {
    document.documentElement.classList.remove('com3d');
    canvas.hidden = caixa.hidden = true;
  });
}
