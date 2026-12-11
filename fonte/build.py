# -*- coding: utf-8 -*-
"""Monta globo/index.html e o blog a partir do conteúdo do site atual (fonte/conteudo).

Uso: python fonte/build.py
Os textos da home ficam neste arquivo: edite aqui e rode de novo.
"""
import html
import json
import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITE = RAIZ / "globo"
CONTEUDO = RAIZ / "fonte" / "conteudo"
BASE = "https://hubvistos.com.br"
WA = "https://wa.me/5541999810368"
# muda a cada geração, para o navegador do celular não usar CSS e JS antigos
import time
VERSAO = time.strftime("%Y%m%d%H%M")

MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()


def wa(texto=""):
    from urllib.parse import quote
    return WA + ("?text=" + quote(texto) if texto else "")


def e(s):
    return html.escape(s, quote=True)


def logo():
    svg = (SITE / "logo-hub.svg").read_text(encoding="utf-8")
    svg = re.sub(r"<\?xml[^>]*>|<!--.*?-->|<defs>.*?</defs>", "", svg, flags=re.S).strip()
    svg = svg.replace('class="st0"', 'class="logo-escuro"').replace('class="st1"', 'class="logo-sol"').replace('class="st2"', 'class="logo-verde"')
    return svg.replace("<svg ", '<svg role="img" aria-label="Hub Vistos Consulares" ', 1).replace(' id="Layer_1"', "")


def seta(rotulo, href, extra=""):
    if href.startswith(WA) and not extra:
        extra = ' target="_blank" rel="noopener"'
    return f'<a class="seta" href="{e(href)}"{extra}><span>{rotulo}</span><i aria-hidden="true">→</i></a>'


def botao(rotulo, href):
    extra = ' target="_blank" rel="noopener"' if href.startswith(WA) else ""
    return f'<a class="botao" href="{e(href)}"{extra}>{rotulo}</a>'


def lista(itens):
    return '<ul class="lista">' + "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in itens) + "</ul>"


def bloco(miolo, classe="", ident=""):
    ident = f' id="{ident}"' if ident else ""
    return f'<div class="bloco {classe}"{ident}><div class="coluna some">{miolo}</div></div>'


def relativo(doc, raiz):
    """Troca caminhos que começam na raiz do site por caminhos relativos, para o site funcionar
    também dentro de uma subpasta (GitHub Pages). raiz: "" na home, "../" no índice do blog, "../../" nos artigos."""
    doc = doc.replace('="/"', f'="{raiz or "./"}"').replace('="/#', f'="{raiz}#')
    return re.sub(r'="/(?!/)', f'="{raiz}', doc)


def pagina(titulo, descricao, canonico, corpo, classe="", scripts=("site",), ld=None, raiz=""):
    menu = [("Visto americano", "/#visto-americano"), ("Outros destinos", "/#canada"), ("Quem somos", "/quem-somos/"), ("Blog", "/blog/"), ("Dúvidas", "/#duvidas"), ("Contato", "/#contato")]
    itens = "".join(f'<a href="{h}">{t}</a>' for t, h in menu)
    js = "".join(f'<script type="module" src="/{s}.js?v={VERSAO}"></script>\n' for s in scripts)
    dados = "".join(f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>\n' for d in (ld or []))
    importmap = '<script type="importmap">\n{ "imports": { "three": "https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.module.min.js" } }\n</script>\n' if "globo" in scripts else ""
    html_final = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descricao)}">
<link rel="canonical" href="{canonico}">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500&display=swap">
<link rel="stylesheet" href="/estilo.css?v={VERSAO}">
{importmap}{js}{dados}</head>
<body class="{classe}">
<a class="pular" href="#conteudo">Ir para o conteúdo</a>
<header class="topo">
  <a class="marca" href="/">{logo()}</a>
  <nav class="menu" aria-label="Principal">{itens}</nav>
  <details class="menu-movel"><summary>Menu</summary><nav aria-label="Principal, celular">{itens}</nav></details>
  <a class="falar" href="{WA}" target="_blank" rel="noopener">WhatsApp</a>
</header>
<main id="conteudo">
{corpo}
</main>
<a class="whats-flutuante" href="{WA}" target="_blank" rel="noopener" aria-label="Falar com a Hub no WhatsApp"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.2a8.8 8.8 0 0 0-7.6 13.2L3.2 20.8l4.5-1.2A8.8 8.8 0 1 0 12 3.2z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M9.1 7.9c.2-.4.4-.4.7-.4h.5c.2 0 .4.1.5.4l.6 1.5c.1.2 0 .4-.1.6l-.5.6c.6 1.1 1.4 1.9 2.5 2.5l.6-.5c.2-.2.4-.2.6-.1l1.5.6c.3.1.4.3.4.5v.5c0 .3-.1.5-.4.7-.5.4-1.2.6-1.9.4-2.5-.7-4.4-2.6-5.1-5.1-.2-.7 0-1.4.5-2.2z" fill="currentColor"/></svg></a>
<footer class="rodape" data-tema="escuro">
  <p>Hub Vistos · Assessoria e consultoria de vistos consulares · Shopping Pátio Batel, Curitiba · Atendimento de segunda a sábado, das 10h às 21h</p>
  <p><a href="{WA}">(41) 9 9981-0368</a> · <a href="mailto:contato@hubvistos.com.br">contato@hubvistos.com.br</a> · <a href="/politicas-de-privacidade/">Política de privacidade</a></p>
  <p class="aviso">A Hub é uma assessoria privada e independente, sem vínculo com consulados ou órgãos de imigração. A decisão sobre o visto é sempre da autoridade responsável.</p>
</footer>
</body>
</html>
"""
    return relativo(html_final, raiz)


# ---------------------------------------------------------------- blog
PERMITIDAS = {"h2", "h3", "h4", "p", "ul", "ol", "li", "a", "img", "strong", "em", "figure", "figcaption", "blockquote", "br"}


def baixar(url):
    url = url.replace("http://", "https://")
    nome = url.rsplit("/", 1)[-1].lower()
    destino = SITE / "blog" / "img" / nome
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        destino.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    return "/blog/img/" + nome


class Limpa(HTMLParser):
    def __init__(self, slugs):
        super().__init__(convert_charrefs=True)
        self.saida, self.slugs, self.links = [], slugs, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in PERMITIDAS:
            return
        if tag == "img":
            self.saida.append(f'<img src="{baixar(a["src"])}" alt="{e(a.get("alt") or "")}" width="{a.get("width", "")}" height="{a.get("height", "")}" loading="lazy">')
        elif tag == "a":
            href = (a.get("href") or "#").replace("http://hubvistos", "https://hubvistos")
            for s in self.slugs:
                if href.rstrip("/").endswith("/blog/" + s):
                    href = f"/blog/{s}/"
            self.saida.append(f'<a href="{e(href)}">')
        else:
            self.saida.append(f"<{tag}>")

    def handle_endtag(self, tag):
        if tag in PERMITIDAS and tag not in ("img", "br"):
            self.saida.append(f"</{tag}>")

    def handle_data(self, data):
        self.saida.append(e(data))


def texto(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def ler_posts():
    brutos = json.loads((CONTEUDO / "posts.json").read_text(encoding="utf-8"))
    slugs = [p["slug"] for p in brutos]
    posts = []
    for p in brutos:
        limpo = Limpa(slugs)
        limpo.feed(p["content"]["rendered"])
        corpo = "".join(limpo.saida)
        capa = p["_embedded"]["wp:featuredmedia"][0]
        yoast = p.get("yoast_head_json") or {}
        termos = [t["name"] for g in p["_embedded"].get("wp:term", []) for t in g]
        resumo = yoast.get("description") or texto(p["excerpt"]["rendered"])
        a, m, d = p["date"][:10].split("-")
        posts.append({
            "slug": p["slug"], "titulo": texto(p["title"]["rendered"]), "corpo": corpo,
            "capa": baixar(capa["source_url"]), "alt": capa.get("alt_text") or texto(p["title"]["rendered"]),
            "seo": (yoast.get("title") or texto(p["title"]["rendered"])).replace(" - Hub Vistos", " | Hub Vistos"),
            "resumo": resumo, "categoria": termos[-1] if termos else "Vistos",
            "iso": p["date"][:10], "data": f"{int(d)} de {MESES[int(m) - 1]} de {a}",
        })
    return posts


def carrossel(posts):
    cartoes = "".join(
        f'<a class="cartao" href="/blog/{p["slug"]}/" data-i="{i}"><img src="{p["capa"]}" alt="{e(p["alt"])}" loading="lazy" draggable="false"></a>'
        for i, p in enumerate(posts))
    legendas = "".join(
        f'<article class="legenda" data-i="{i}"><h3>{e(p["titulo"])}</h3><p>{e(p["resumo"])}</p>{seta("Ler artigo", "/blog/" + p["slug"] + "/")}</article>'
        for i, p in enumerate(posts))
    pontos = "".join(f'<button type="button" data-i="{i}" aria-label="Mostrar artigo {i + 1}"></button>' for i in range(len(posts)))
    return f"""<div class="carrossel">
  <div class="trilho">{cartoes}</div>
  <div class="pontos">{pontos}</div>
  <div class="legendas">{legendas}</div>
</div>"""


def gerar_blog(posts):
    for p in posts:
        outros = [o for o in posts if o is not p][:3]
        relacionados = "".join(f'<li><a href="/blog/{o["slug"]}/">{e(o["titulo"])}</a></li>' for o in outros)
        corpo = f"""<article class="artigo">
  <p class="trilha"><a href="/">Início</a> / <a href="/blog/">Blog</a></p>
  <h1>{e(p["titulo"])}</h1>
  <p class="data"><time datetime="{p["iso"]}">{p["data"]}</time> · {e(p["categoria"])}</p>
  <img class="capa" src="{p["capa"]}" alt="{e(p["alt"])}">
  {p["corpo"]}
  <aside class="chamada"><p>Cada caso tem um detalhe. Conte o seu antes de pagar a taxa.</p>{botao("Falar com a Hub", WA)}</aside>
  <h2>Leia também</h2>
  <ul>{relacionados}</ul>
</article>"""
        ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["titulo"], "datePublished": p["iso"],
               "image": BASE + p["capa"], "publisher": {"@type": "Organization", "name": "Hub Vistos"}}]
        pasta = SITE / "blog" / p["slug"]
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "index.html").write_text(pagina(p["seo"], p["resumo"], f'{BASE}/blog/{p["slug"]}/', corpo, "leitura", ld=ld, raiz="../../"), encoding="utf-8")
    cards = "".join(
        f'<li><a href="/blog/{p["slug"]}/"><img src="{p["capa"]}" alt="" loading="lazy"><h2>{e(p["titulo"])}</h2><p>{e(p["resumo"])}</p></a></li>'
        for p in posts)
    corpo = f'<section class="indice"><h1>Blog Hub Vistos: vistos, passaporte e viagens</h1><p>Visto americano, Canadá, México, Austrália, Europa e Ásia: regras, custos e passo a passo, escritos por quem acompanha esses processos todos os dias.</p><ul>{cards}</ul></section>'
    (SITE / "blog" / "index.html").write_text(pagina(
        "Blog sobre vistos, passaporte e viagens | Hub Vistos",
        "Guias da Hub Vistos sobre visto americano, eTA do Canadá, México, Austrália, Europa, passaporte e seguro viagem.",
        BASE + "/blog/", corpo, "leitura", raiz="../"), encoding="utf-8")


# ---------------------------------------------------------------- home
FAQ = [
    ("Posso pedir o visto sozinho?", "Pode. O pedido é feito por você, no consulado. A Hub entra para quem quer clareza: identificar o visto certo para o seu objetivo, conferir o perfil e os documentos e acompanhar o processo até a resposta."),
    ("A Hub garante a aprovação do visto?", "Não. Quem aprova ou nega é o consulado. A Hub não promete milagre. Promete responsabilidade: olhar o seu caso com honestidade, organizar o que dá para organizar e te acompanhar até a resposta."),
    ("Se o visto for negado, perco o que paguei?", "A negativa não desfaz a análise, a checagem dos documentos e o acompanhamento. A taxa paga ao consulado segue a regra do próprio consulado. O que a Hub cobra, e em que condição, fica escrito na proposta, antes de você decidir."),
    ("Quanto custa a assessoria de visto?", "Depende do visto e do seu caso. Por isso a primeira conversa é sem compromisso: você conta a situação e a gente explica o caminho e o orçamento."),
    ("Quanto tempo leva para sair o visto?", "Varia conforme o país, o tipo de visto e a agenda do consulado. Na análise do seu caso, a gente passa um prazo realista, sem chute."),
    ("Como sei qual visto é o certo para mim?", "Pelo que você quer fazer: turismo, estudo, trabalho ou morar fora. Estados Unidos, Canadá e Austrália têm mais de um tipo de visto. A Hub olha o seu perfil e indica o caminho antes de qualquer documento."),
    ("Preciso ir até Curitiba?", "Não necessariamente. O atendimento presencial é no Batel, em Curitiba, de segunda a sábado. Se você estiver em outra cidade, o atendimento também é online."),
    ("Como começa o atendimento?", "Com uma conversa. Você chama no WhatsApp, conta a sua situação e a gente explica o caminho, os documentos e o orçamento. Sem compromisso nessa primeira conversa."),
]


ASSUNTOS = ["Visto americano", "Visto canadense", "Visto mexicano", "Visto australiano", "Visto taiwanês", "Visto vietnamita",
            "Visto de imigrante ou Green Card", "Renovação de visto", "Visto negado", "Assessoria consular", "Outro assunto"]


def formulario():
    opcoes = "".join(f"<option>{a}</option>" for a in ASSUNTOS)
    return f"""<form class="contato" data-whats="{WA}" novalidate>
        <label>Seu nome<input name="nome" autocomplete="name" required></label>
        <label>Assunto<select name="assunto">{opcoes}</select></label>
        <label class="larga">Conte em poucas palavras<textarea name="msg" rows="2" placeholder="Para onde quer ir, quantas pessoas, se já teve visto negado…"></textarea></label>
        <button class="botao" type="submit">Continuar no WhatsApp</button>
        <p class="nota">Ao enviar, o WhatsApp abre com a mensagem pronta. Nada é guardado neste site.</p>
      </form>"""


ROTA = [("EUA", "visto-americano"), ("Canadá", "canada"), ("México", "mexico"), ("Austrália", "australia"), ("Taiwan", "taiwan"), ("Vietnã", "vietna")]


def rota():
    itens = "".join(f'<li><a href="#{i}" data-alvo="{i}">{n}</a></li>' for n, i in ROTA)
    return f"""<nav class="rota" aria-label="Destinos">
  <span class="rota-titulo">Sua rota</span>
  <button class="rota-atual" type="button" aria-expanded="false"><span class="rota-num">1/{len(ROTA)}</span><span class="rota-nome">{ROTA[0][0]}</span></button>
  <ol class="rota-lista">{itens}</ol>
  <a class="rota-topo" href="#conteudo" aria-label="Voltar ao topo">↑</a>
</nav>"""


def cidade():
    blocos = [
        bloco(f"""<h1>Assessoria e consultoria para visto americano em Curitiba</h1>
<p class="guia">Do DS-160 à entrevista no consulado, analisamos o seu caso antes de qualquer formulário ou taxa. Também cuidamos de visto de imigrante, Green Card e vistos para Canadá, México, Austrália, Taiwan e Vietnã. No Shopping Pátio Batel e online para todo o Brasil.</p>
{botao("Avaliar meu caso", WA)}""", "abre"),
        bloco(f"""<h2>Por que contar com uma assessoria de visto americano</h2>
<p>A maioria das negativas vem de algo que dava para evitar: uma resposta do formulário que não bate com o que se diz na entrevista, um vínculo com o Brasil mal explicado, um documento que não sustenta o que foi declarado.</p>
<p>A taxa consular não é devolvida se o visto for negado. Por isso a conferência vem antes do pagamento.</p>
{seta("Avaliar meu caso no WhatsApp", wa("Olá, quero assessoria para o visto americano"))}""", ident="visto-americano"),
        bloco("<h2>Tipos de visto americano: qual é o seu?</h2>" + lista([
            ("B1/B2: turismo e negócios", "Passeio, visita à família, tratamento médico, reuniões, feiras e conferências. Não autoriza trabalho remunerado."),
            ("F-1 e M-1: estudo", "Cursos acadêmicos (F-1) e cursos técnicos ou vocacionais (M-1)."),
            ("J-1: intercâmbio", "Programas de intercâmbio, estágio e pesquisa com patrocinador."),
            ("H-1B, L-1 e O-1: trabalho", "Exigem empregador ou patrocinador, cada um com critérios próprios."),
            ("C-1: trânsito", "Para quem só faz conexão nos Estados Unidos."),
        ]) + "<p>O Brasil não participa do programa de isenção de visto (ESTA): para viajar aos Estados Unidos com passaporte brasileiro, é preciso visto.</p>"),
        bloco("""<h2>DS-160, agendamento e entrevista no consulado</h2>
<p>O DS-160 é preenchido em inglês, e cada campo vira uma informação que o oficial lê como verdade. A Hub revisa as respostas antes do envio, orienta o pagamento no canal oficial e prepara você para a entrevista.</p>
<p>Curitiba não tem consulado americano. As entrevistas acontecem em São Paulo, Rio de Janeiro, Brasília, Recife ou Porto Alegre, e avaliamos com você a melhor cidade para a sua agenda.</p>""" + seta("Agendar com a Hub", wa("Olá, quero ajuda com o DS-160 e o agendamento do visto americano"))),
        bloco("""<h2>Renovação do visto americano e visto negado</h2>
<p>As regras de renovação e de dispensa de entrevista mudaram há pouco e mudam com frequência. Confirmamos a sua situação antes de qualquer passo.</p>
<p>Teve o visto negado? Pedir de novo sem mudar nada costuma repetir o resultado. Analisamos o que pode ter pesado e dizemos com honestidade se, e quando, vale tentar outra vez.</p>""" + seta("Analisar uma negativa", wa("Olá, tive um visto negado e quero entender o que fazer"))),
        bloco(f"""<h2>Visto de imigrante e Green Card</h2>
<p>O Green Card é a residência permanente nos Estados Unidos e pode vir por família, emprego, investimento (EB-5) e outras bases. Para quem está no Brasil, o caso segue pelo consulado: NVC, formulário DS-260, exame médico e entrevista no Rio de Janeiro.</p>
{seta("Conversar sobre Green Card", wa("Olá, quero saber sobre visto de imigrante e Green Card"))}"""),
    ]
    return f"""<section class="cidade" aria-label="Visto americano">
  <div class="fundo">
    <img class="foto" src="/nyc.webp" alt="" fetchpriority="high">
    <div class="veu"></div>
    <img class="vapor" src="/cloud-wisp-organic.webp" alt="">
  </div>
  <div class="blocos">{"".join(blocos)}<div class="respiro"></div></div>
</section>"""


CTA_PAIS = {
    "canada": ("Quero ajuda com o visto canadense", "Olá, quero assessoria para o visto canadense"),
    "mexico": ("Quero ajuda com o visto mexicano", "Olá, quero assessoria para o visto mexicano"),
    "australia": ("Quero ajuda com o visto australiano", "Olá, quero assessoria para o visto australiano"),
    "taiwan": ("Quero ajuda com o visto de Taiwan", "Olá, quero assessoria para o visto de Taiwan"),
    "vietna": ("Quero ajuda com o e-visa do Vietnã", "Olá, quero assessoria para o e-visa do Vietnã"),
}


def pais(ident, nome, imagem, intro, extras="", escuro=False, lado=1, fato=""):
    # o último bloco de cada país termina com uma chamada para o WhatsApp
    if extras and ident in CTA_PAIS:
        rotulo, msg = CTA_PAIS[ident]
        corte = extras.rindex("</div></div>")
        extras = extras[:corte] + f'<p class="fecho">{botao(rotulo, wa(msg))}</p>' + extras[corte:]
    tema = ' data-tema="escuro"' if escuro else ""
    return f"""<section class="pais{' escuro' if escuro else ''}" data-nuvem="{e("|" + nome + "|" + fato)}" data-lado="{lado}"{tema}>
  <span class="ancora" id="{ident}"></span>
  <div class="fundo"><img class="paisagem" src="/{imagem}.webp" alt="" loading="lazy"><div class="veu"></div></div>
  <div class="blocos">
    <div class="intro"><div class="fixo"><div class="coluna capitulo-texto some">{intro}</div></div></div>
    {extras}<div class="respiro"></div>
  </div>
</section>"""


def paises():
    canada = pais("canada", "Canadá", "canada", f"""<h2>Assessoria para visto canadense</h2>
<p>No Canadá a decisão costuma sair dos documentos e formulários enviados online, em regra sem entrevista. Uma incoerência ou um comprovante que falta pode virar recusa, sem chance de explicar pessoalmente.</p>
{seta("Falar sobre o visto canadense", wa("Olá, quero assessoria para o visto canadense"))}""",
        bloco("<h2>eTA ou visto de visitante?</h2>" + lista([
            ("eTA", "Autorização eletrônica para quem viaja de avião e tem visto americano válido ou teve visto canadense nos últimos 10 anos."),
            ("Visto de visitante", "Para passeio, visitas, negócios e cursos de até 6 meses."),
            ("Permissão de estudo ou de trabalho", "Para cursos com mais de 6 meses ou para quem tem oferta de emprego."),
        ]) + "<p>A Hub verifica a elegibilidade, organiza os comprovantes financeiros e de vínculo, preenche o portal IRCC e orienta a biometria.</p>"),
        fato="O Canadá tem mais lagos do que todo o resto do mundo junto. Dá para perder a conta, só não dá para perder um documento.")
    australia = pais("australia", "Austrália", "australia", f"""<h2>Assessoria para visto australiano</h2>
<p>Com passaporte brasileiro, quem vai passear pede o visto de visitante (subclasse 600). Guia que fala em eVisitor ou ETA trata de autorizações de outros países.</p>
{seta("Falar sobre o visto australiano", wa("Olá, quero assessoria para o visto australiano"))}""",
        bloco("<h2>Um visto para cada objetivo</h2>" + lista([
            ("Visitante, subclasse 600", "Turismo, visita a família e amigos, negócios curtos e cursos de até 12 semanas. Não autoriza trabalho."),
            ("Estudante, subclasse 500", "Estudo mais longo em instituição reconhecida, com matrícula e comprovações próprias."),
            ("Trabalho, parceiro e residência", "Cada um tem patrocinador, provas e processo específicos."),
        ]) + "<p>A Austrália avalia se a visita é temporária e se há motivos para voltar. Organizamos esses documentos com você, do início ao envio.</p>"), lado=-1,
        fato="Na Austrália há mais cangurus do que gente. Na fila da imigração, por enquanto, só gente.")
    # México, Taiwan e Vietnã: regras pesquisadas em dez/2026 em fontes não oficiais; confirmar nos consulados antes de publicar
    mexico = pais("mexico", "México", "mexico", f"""<h2>Assessoria para visto mexicano</h2>
<p>Quem tem visto americano válido costuma entrar no México sem visto mexicano. Quem não tem precisa de visto consular ou, em alguns casos de viagem aérea, da autorização eletrônica (SAE). A diferença está nos detalhes, e eles mudam.</p>
{seta("Ver se preciso de visto para o México", wa("Olá, quero saber se preciso de visto para o México"))}""",
        bloco("<h2>Visto para o México: em qual caso você está</h2>" + lista([
            ("Com visto válido dos EUA, Canadá, Reino Unido, Japão ou Schengen", "Em regra, entra a turismo ou negócios sem visto mexicano, apresentando o passaporte e o visto, que precisa estar válido no dia da entrada. Visto vencido não serve."),
            ("Sem nenhum desses vistos", "Autorização eletrônica (SAE), quando o caso se encaixa, ou visto consular de visitante, com agendamento e documentos no consulado do México."),
            ("Estudo, trabalho ou residência", "Pedem visto próprio, solicitado no consulado antes da viagem."),
        ]) + "<p>Como visitante, a permanência pode chegar a 180 dias, definida pelo agente de imigração na chegada. A Hub confere o seu caso, prepara os documentos e acompanha o pedido, para ninguém descobrir no aeroporto que faltava um papel.</p>"),
        fato="A Cidade do México foi erguida sobre um lago e afunda alguns centímetros por ano. Seu planejamento não precisa ir junto.")
    taiwan = pais("taiwan", "Taiwan", "taiwan", f"""<h2>Assessoria para visto de Taiwan</h2>
<p>Ao contrário de boa parte da Ásia, Taiwan não dispensa o visto de turista para brasileiros. O pedido é feito antes da viagem, no Escritório Econômico e Cultural de Taipei no Brasil, e guias desatualizados que dizem o contrário ainda travam muita viagem.</p>
{seta("Falar sobre o visto de Taiwan", wa("Olá, quero tirar o visto para Taiwan"))}""",
        bloco("<h2>Como é o visto para Taiwan</h2>" + lista([
            ("Visto de visitante", "Turismo, visita a amigos e família e viagens de negócios, com entrada única ou múltipla."),
            ("Estudo e trabalho", "Têm vistos próprios, com carta da instituição de ensino ou do empregador em Taiwan."),
            ("Cartão de chegada", "Taiwan pede um formulário de chegada preenchido online antes do embarque, à parte do visto."),
        ]) + "<p>A Hub organiza o pedido inteiro: formulário, roteiro, comprovantes financeiros e de vínculo com o Brasil e a entrega no escritório de Taipei.</p>"),
        lado=-1, fato="Em Taiwan, o caminhão de lixo passa pela rua tocando Beethoven. Quem ouve desce com o saco na mão.")
    vietna = pais("vietna", "Vietnã", "vietna", f"""<h2>Assessoria para visto do Vietnã</h2>
<p>Para brasileiros, o caminho é o e-visa: pedido pela internet, válido por até 90 dias, com entrada única ou múltipla. Parece simples, mas um nome digitado diferente do passaporte, ou um site que imita o portal oficial, basta para estragar a chegada.</p>
{seta("Pedir ajuda com o e-visa do Vietnã", wa("Olá, quero ajuda com o e-visa do Vietnã"))}""",
        bloco("<h2>E-visa do Vietnã, passo a passo</h2>" + lista([
            ("Portal oficial", "O pedido é feito no portal do governo vietnamita. Sites parecidos cobram mais e nem sempre entregam o visto."),
            ("Dados e foto", "Nome, passaporte, datas e local de entrada precisam bater exatamente com a viagem."),
            ("Aprovação", "Costuma sair em alguns dias úteis. Leve o visto impresso junto com o passaporte."),
            ("Mais de 90 dias, trabalho ou estudo", "Exigem outro tipo de visto, com patrocinador no Vietnã."),
        ])), fato="O Vietnã é o segundo maior produtor de café do mundo. O primeiro você conhece bem.")
    return canada + mexico + australia + taiwan + vietna


def avaliacoes():
    """Faixa de avaliações do Google em duas fileiras que correm em sentidos opostos."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from avaliacoes import AVALIACOES, PERFIL_GOOGLE
    if not AVALIACOES:
        return ""
    estrelas = '<span class="estrelas" aria-label="5 estrelas">★★★★★</span>'
    cartoes = [f'<figure class="aval">{estrelas}<blockquote>{e(a["texto"])}</blockquote><figcaption><strong>{e(a["nome"])}</strong> · {e(a.get("quando", ""))}</figcaption></figure>' for a in AVALIACOES]
    meio = (len(cartoes) + 1) // 2
    def fileira(itens, classe):
        # repete a fileira para a animação emendar sem corte
        return f'<div class="fileira {classe}"><div class="faixa">{"".join(itens)}</div><div class="faixa" aria-hidden="true">{"".join(itens)}</div></div>'
    return f"""<section class="avaliacoes" id="avaliacoes">
  <h2>Quem já viajou com a Hub</h2>
  <p class="nota-google"><span class="estrelas">★★★★★</span> Nota 5,0 no Google</p>
  {fileira(cartoes[:meio], "vai")}
  {fileira(cartoes[meio:] or cartoes[:meio], "volta")}
  <p class="todos">{seta("Ver todas no Google", PERFIL_GOOGLE, ' target="_blank" rel="noopener"')}</p>
</section>"""


def home(posts):
    consular = f"""<section class="consular" id="assessoria-consular">
  <div class="dupla">
    <div class="some">
      <h2>Assessoria consular: despachante consular em Curitiba</h2>
      <p>Consulados e embaixadas têm regras próprias para formulários, documentos, prazos e agendamentos. Errar um detalhe significa refazer, esperar de novo ou perder a data.</p>
      {seta("Pedir um serviço consular", wa("Olá, preciso de um serviço de assessoria consular"))}
    </div>
    <div class="some">{lista([
        ("Agendamentos e protocolos", "Data, documentação e entrega do pedido no consulado ou embaixada."),
        ("Conferência de formulários", "Revisão antes do envio, para evitar exigência por detalhe."),
        ("Apostilamento e legalização", "Para documento brasileiro que será usado no exterior."),
        ("Tradução juramentada", "Encaminhamento a tradutores juramentados de confiança."),
        ("Retirada de documentos e passaportes", "Buscamos e devolvemos, sem você precisar ir ao órgão."),
    ])}</div>
  </div>
  <div class="sobre some">
    <h2>16 anos de experiência em vistos</h2>
    <p>A Hub foi fundada em 2023 por Cristina Gomes de Brito Levandoski, depois de 13 anos de atuação no mercado de vistos, e já acompanha uma história de mais de 10 mil clientes atendidos. O compromisso é entender o caso antes de indicar um caminho. Não prometemos aprovação.</p>
    {seta("Conheça a Hub e a fundadora", "/quem-somos/")}
  </div>
</section>"""
    faq = '<section class="duvidas" id="duvidas"><h2>Dúvidas frequentes sobre assessoria de visto</h2>' + "".join(
        f"<details><summary>{e(q)}</summary><p>{e(r)}</p></details>" for q, r in FAQ) + "</section>"
    blog = f"""<section class="diario" id="blog" data-tema="escuro">
  <h2>Do blog: vistos e viagens na prática</h2>
  {carrossel(posts[:6])}
  <p class="todos">{seta("Todos os artigos", "/blog/")}</p>
</section>"""
    etapas = ["Análise do perfil", "Visto certo para o objetivo", "Documentos", "Formulários", "Agendamento", "Preparo para a entrevista", "Acompanhamento até a resposta"]
    passos = "".join(f"<li><span>{i:02d}</span>{t}</li>" for i, t in enumerate(etapas, 1))
    globo = f"""<section class="globo" id="mundo" data-tema="escuro" data-nuvem="{e("|O mundo|São 195 países no mapa. A gente conhece o caminho para cada um.")}">
  <div class="palco">
    <img class="poster" src="/poster.webp" alt="" loading="lazy">
    <canvas aria-hidden="true"></canvas>
    <div class="rotulos" aria-hidden="true"></div>
    <div class="chamada-final">
      <h2>O mundo é grande. O caminho até ele, a gente organiza</h2>
      <p>Viajar começa bem antes do embarque. Entre a vontade de ir e o carimbo no passaporte existe um processo inteiro, e é dele que a Hub cuida, para qualquer país que exija visto.</p>
      <ol class="etapas">{passos}</ol>
      {botao("Falar com a Hub no WhatsApp", WA)}
    </div>
  </div>
</section>"""
    contato = f"""<section class="fim-contato" id="contato">
  <div class="dupla">
    <div>
      <h2>Vamos começar pelo seu caso</h2>
      <p>Conte para onde vai e o que pretende fazer. A primeira conversa é sem compromisso e o WhatsApp abre com a sua mensagem pronta.</p>
      <ul class="dados">
        <li><strong>Endereço</strong>Shopping Pátio Batel, Curitiba</li>
        <li><strong>Horário</strong>Segunda a sábado, das 10h às 21h, e online para todo o Brasil</li>
        <li><strong>WhatsApp</strong><a href="{WA}" target="_blank" rel="noopener">(41) 9 9981-0368</a></li>
        <li><strong>E-mail</strong><a href="mailto:contato@hubvistos.com.br">contato@hubvistos.com.br</a></li>
      </ul>
    </div>
    {formulario()}
  </div>
</section>"""
    ld = [
        {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "Hub Vistos", "url": BASE + "/", "telephone": "+55 41 99981-0368",
         "email": "contato@hubvistos.com.br", "address": {"@type": "PostalAddress", "streetAddress": "Shopping Pátio Batel", "addressLocality": "Curitiba", "addressRegion": "PR", "addressCountry": "BR"},
         "areaServed": "BR"},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in FAQ]},
    ]
    corpo = rota() + cidade() + paises() + globo + consular + avaliacoes() + faq + blog + contato
    return pagina("Assessoria e consultoria para visto americano em Curitiba | Hub Vistos",
                  "Assessoria e consultoria para visto americano em Curitiba: análise do caso, DS-160, agendamento e preparo para a entrevista. Também Green Card, Canadá, México, Austrália, Taiwan e Vietnã.",
                  BASE + "/", corpo, "inicio", ("site", "nuvens", "globo"), ld)


def ler_novos():
    """Artigos escritos para o novo blog (fonte/artigos_novos.py), com capa gerada no ComfyUI."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from artigos_novos import ARTIGOS
    novos = []
    for a in ARTIGOS:
        capa = f"/blog/img/{a['capa']}.webp"
        if not (SITE / capa.lstrip("/")).exists():
            capa = "/blog/img/como-funciona-o-agendamento-do-visto-americano.jpg"  # provisória até gerar a capa
        ano, m, d = a["data"].split("-")
        novos.append({"slug": a["slug"], "titulo": a["titulo"], "corpo": a["corpo"], "capa": capa, "alt": "",
                      "seo": a["seo"], "resumo": a["resumo"], "categoria": a["categoria"],
                      "iso": a["data"], "data": f"{int(d)} de {MESES[int(m) - 1]} de {ano}"})
    return novos


def gerar_quem_somos():
    valores = [
        ("Atendimento humano e personalizado", "Ouvir com atenção, acolher as dúvidas e reconhecer que cada cliente tem necessidades próprias."),
        ("Ética e transparência", "Orientar com honestidade sobre possibilidades, exigências, custos e prazos, mantendo expectativas realistas."),
        ("Compromisso com cada processo", "Cuidar dos detalhes, acompanhar as etapas e manter o cliente informado ao longo da jornada."),
        ("Conhecimento em constante evolução", "Unir experiência e atualização para oferecer orientações responsáveis e bem fundamentadas."),
        ("Confiança e discrição", "Tratar informações, documentos e planos de cada cliente com respeito e confidencialidade."),
        ("Respeito aos sonhos e projetos", "Entender a importância de cada viagem, reencontro, oportunidade ou mudança de vida."),
    ]
    lista_valores = "".join(f"<li><span>{i:02d}</span><h3>{t}</h3><p>{d}</p></li>" for i, (t, d) in enumerate(valores, 1))
    corpo = f"""<div class="sobre-pagina">
<section class="sobre-abre">
  <div>
    <p class="trilha"><a href="/">Início</a> / Quem somos</p>
    <h1>Quem somos: 16 anos de experiência em vistos</h1>
    <p>A Hub Vistos nasceu da experiência de quem conhece o mercado de vistos por dentro e percebeu que ainda havia espaço para fazer diferente: entender o caso antes de indicar um caminho.</p>
    <ul class="numeros"><li><strong>16 anos</strong>de experiência em vistos</li><li><strong>+10 mil</strong>clientes atendidos</li><li><strong>Curitiba</strong>e online para todo o Brasil</li></ul>
  </div>
  <img src="/quem-somos/hero-quem-somos.webp" alt="Atendimento na Hub Vistos, no Shopping Pátio Batel" width="1600" height="900">
</section>

<section class="fundadora">
  <img src="/quem-somos/cristina-retrato.webp" alt="Cristina Gomes de Brito Levandoski, fundadora da Hub Vistos" width="1100" height="1650" loading="lazy">
  <div>
    <p class="cargo">Fundadora da Hub Vistos</p>
    <h2>Cristina Gomes de Brito Levandoski</h2>
    <p>Cristina fundou a Hub Vistos em agosto de 2023, depois de 13 anos de atuação no mercado de vistos. Apaixonada por viagens, e em especial pelos Estados Unidos, ela percebeu ao longo dessa trajetória que muita gente não precisava só de alguém para preencher formulários ou organizar documentos.</p>
    <p>Precisava de alguém que entendesse o seu caso, ouvisse o que a pessoa queria e acompanhasse o processo de perto, com honestidade sobre o que depende dela e o que depende do consulado. Foi dessa percepção que nasceu a Hub.</p>
    <p>Hoje, somando os anos antes e depois da Hub, são 16 anos dedicados a vistos e mais de 10 mil clientes atendidos, cada um com uma história diferente por trás do pedido.</p>
    {seta("Falar com a Cris e a equipe", WA)}
  </div>
</section>

<section class="sobre-bloco">
  <img src="/quem-somos/quem-somos-transparencia.webp" alt="Conferência de documentos na Hub Vistos" width="1100" height="1650" loading="lazy">
  <div>
    <h2>Transparência antes de qualquer promessa</h2>
    <p>Na Hub, o cliente entende o próprio caso antes de decidir. Explicamos o que pode ser feito, quais documentos importam e o que depende do consulado, do primeiro contato até a resposta.</p>
    <p>Não prometemos aprovação. Prometemos conduzir o processo com responsabilidade, conhecimento e clareza.</p>
    <h2>Presencial no Batel, online para todo o Brasil</h2>
    <p>O atendimento presencial é no Shopping Pátio Batel, em Curitiba, de segunda a sábado, das 10h às 21h. Quem está em outra cidade é atendido online, com o mesmo acompanhamento.</p>
    <p>Para nós, um processo de visto não é uma sequência de formulários. É uma viagem sendo planejada, um estudo que pode mudar uma carreira, uma visita à família ou um projeto de vida.</p>
  </div>
</section>

<section class="missao">
  <div class="dupla">
    <div><h2>Missão</h2><p>Facilitar o caminho de quem deseja viajar, estudar, trabalhar ou viver no exterior, com assessoria em vistos e processos imigratórios feita com conhecimento, clareza e acompanhamento próximo.</p></div>
    <div><h2>Visão</h2><p>Ser referência em assessoria de vistos e consultoria imigratória no Brasil, reconhecida pela confiança dos clientes, pela qualidade das orientações e pelo cuidado em cada etapa.</p></div>
  </div>
  <h2>Valores</h2>
  <ol class="valores">{lista_valores}</ol>
</section>

<section class="sobre-fim">
  <h2>Pronto para começar a sua viagem?</h2>
  <p>Conte o que você pretende fazer e entenda qual é o caminho para o seu caso.</p>
  {botao("Chamar no WhatsApp", WA)}
</section>
</div>"""
    ld = [{"@context": "https://schema.org", "@type": "AboutPage", "name": "Quem somos | Hub Vistos",
           "mainEntity": {"@type": "Organization", "name": "Hub Vistos", "foundingDate": "2023-08",
                          "founder": {"@type": "Person", "name": "Cristina Gomes de Brito Levandoski"}}}]
    pasta = SITE / "quem-somos"
    pasta.mkdir(exist_ok=True)
    (pasta / "index.html").write_text(pagina(
        "Quem somos: 16 anos de experiência em vistos | Hub Vistos",
        "Conheça a Hub Vistos e a fundadora Cristina Gomes de Brito Levandoski: 16 anos de experiência em vistos, atendimento no Pátio Batel, em Curitiba, e online.",
        BASE + "/quem-somos/", corpo, "leitura", ld=ld, raiz="../"), encoding="utf-8")


def gerar_privacidade():
    corpo = f"""<article class="artigo">
  <p class="trilha"><a href="/">Início</a> / Política de privacidade</p>
  <h1>Política de privacidade</h1>
  <p class="data">Última atualização: 11 de dezembro de 2026</p>
  <p>Esta política explica quais dados pessoais a Hub Vistos recebe pelo site e pelos canais de atendimento, para que eles servem, com quem podem ser compartilhados e como você exerce os seus direitos previstos na Lei Geral de Proteção de Dados (Lei nº 13.709/2018, a LGPD).</p>

  <h2>Quem é responsável pelos dados</h2>
  <p>A controladora dos dados é a Hub Vistos Consulares, assessoria privada de vistos com atendimento no Shopping Pátio Batel, Av. do Batel, 1868, loja 338, piso L3, Curitiba (PR). Dúvidas sobre esta política e pedidos sobre os seus dados podem ser enviados para <a href="mailto:contato@hubvistos.com.br">contato@hubvistos.com.br</a> ou pelo WhatsApp <a href="{WA}">(41) 9 9981-0368</a>.</p>

  <h2>Quais dados recebemos</h2>
  <ul>
    <li><strong>No formulário do site:</strong> nome, assunto e a mensagem que você escrever. O formulário não grava nada em servidor: ao enviar, ele abre o WhatsApp com o texto pronto, e a conversa só começa se você mandar a mensagem.</li>
    <li><strong>No atendimento:</strong> para preparar um pedido de visto ou passaporte, podemos precisar de dados de identificação e contato, documentos pessoais, histórico de viagens, informações profissionais, financeiras e familiares, além de fotos. Pedimos só o que o formulário oficial do país ou do órgão exige para o seu caso.</li>
    <li><strong>Na navegação:</strong> como qualquer site, o servidor de hospedagem e os serviços que carregam fontes e bibliotecas registram dados técnicos, como endereço IP, navegador e páginas acessadas.</li>
  </ul>

  <h2>Para que usamos</h2>
  <ul>
    <li>Responder ao seu contato e explicar o caminho para o seu caso.</li>
    <li>Preparar, revisar e acompanhar o seu processo de visto, passaporte ou autorização de viagem, incluindo agendamentos.</li>
    <li>Emitir documentos fiscais e cumprir obrigações legais.</li>
    <li>Manter o site funcionando e seguro.</li>
  </ul>
  <p>As bases legais são a execução do contrato de assessoria e os procedimentos que vêm antes dele, o cumprimento de obrigação legal, o exercício regular de direitos e, quando for o caso, o seu consentimento. Não vendemos dados pessoais e não usamos as informações do seu processo para publicidade.</p>

  <h2>Com quem os dados podem ser compartilhados</h2>
  <ul>
    <li>Com consulados, embaixadas, órgãos de imigração e a Polícia Federal, no envio dos formulários e agendamentos que você contratou. Ao chegar a esses órgãos, os dados passam a seguir as regras deles.</li>
    <li>Com fornecedores que ajudam a operar o atendimento, como WhatsApp, e-mail, armazenamento em nuvem e contabilidade, apenas no necessário.</li>
    <li>Com autoridades, quando houver obrigação legal ou ordem judicial.</li>
  </ul>
  <p>Alguns desses serviços ficam fora do Brasil. Nesses casos, a transferência ocorre para cumprir o serviço que você pediu, nos termos do artigo 33 da LGPD.</p>

  <h2>Cookies</h2>
  <p>Este site não usa cookies de publicidade. Os serviços externos que carregam fontes e componentes da página podem registrar dados técnicos de acesso, conforme as políticas de cada um. Se no futuro passarmos a usar ferramentas de medição de audiência, esta política será atualizada antes.</p>

  <h2>Por quanto tempo guardamos</h2>
  <p>Mantemos os dados do processo enquanto durar a assessoria e, depois disso, pelo prazo necessário para cumprir obrigações legais e fiscais ou para defender direitos. Conversas de quem não chegou a contratar são apagadas quando deixam de ser úteis para o atendimento. Documentos são devolvidos ou descartados com segurança quando não forem mais necessários.</p>

  <h2>Como protegemos</h2>
  <p>O acesso aos dados fica restrito à equipe que cuida do seu processo, em contas protegidas por senha. Nenhum sistema é totalmente imune a incidentes; se acontecer algum que traga risco relevante, você e a Autoridade Nacional de Proteção de Dados (ANPD) serão avisados, como manda a lei.</p>

  <h2>Seus direitos</h2>
  <p>Pela LGPD, você pode pedir a qualquer momento: confirmação de que tratamos os seus dados, acesso a eles, correção de dados incompletos ou errados, anonimização, bloqueio ou eliminação do que for desnecessário, portabilidade, informação sobre com quem foram compartilhados e revogação do consentimento. Basta escrever para <a href="mailto:contato@hubvistos.com.br">contato@hubvistos.com.br</a>. Se não ficar satisfeito com a resposta, você pode procurar a ANPD.</p>

  <h2>Menores de idade</h2>
  <p>Dados de crianças e adolescentes, comuns em pedidos de visto para a família, são tratados com a autorização dos pais ou responsáveis e apenas para o processo contratado.</p>

  <h2>Mudanças nesta política</h2>
  <p>Esta política pode ser atualizada quando o site ou o atendimento mudarem. A data no topo da página mostra a versão em vigor.</p>
</article>"""
    pasta = SITE / "politicas-de-privacidade"
    pasta.mkdir(exist_ok=True)
    (pasta / "index.html").write_text(pagina(
        "Política de privacidade | Hub Vistos",
        "Como a Hub Vistos trata os dados pessoais recebidos pelo site e no atendimento de vistos, e como exercer os seus direitos pela LGPD.",
        BASE + "/politicas-de-privacidade/", corpo, "leitura", raiz="../"), encoding="utf-8")


if __name__ == "__main__":
    gerar_quem_somos()
    gerar_privacidade()
    posts = ler_novos() + ler_posts()
    gerar_blog(posts)
    (SITE / "index.html").write_text(home(posts), encoding="utf-8")
    print("ok:", len(posts), "artigos")
