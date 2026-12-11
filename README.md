# Hub Vistos: protótipo do novo site

Protótipo para aprovação. O site publicado é a pasta `globo/`.

- `fonte/build.py` gera a home e o blog a partir de `fonte/conteudo/` (conteúdo do site atual). Rode `python fonte/build.py` depois de mudar textos.
- `fonte/gerar.py` gera `globo/poster.webp`, a imagem parada do globo.
- Para ver no computador: `python -m http.server 4175 --directory globo` e abra http://127.0.0.1:4175.

As páginas têm `noindex`: o protótipo não aparece no Google.
