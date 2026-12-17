"""Gera uma página HTML real para cada rota do portfólio.

Fonte: src/site.html, o site em uma página só (rotas internas home, curriculo, veloe, tesouro, digio).
Saída: index.html, curriculo/, veloe/, tesouro/, digioone/ e sitemap.xml na raiz do repositório.
Uso (na raiz do repositório): python3 tools/build_pages.py
"""
import re
from pathlib import Path

SITE = "https://carlosmenezes.des.br"
ROUTES = ["home", "curriculo", "veloe", "tesouro", "digio"]
# endereço público de cada rota quando difere do nome interno
SLUG = {"digio": "digioone"}

DESCRIPTIONS = {
    "home": "Portfólio de Carlos Menezes, Product Designer em produtos financeiros e plataformas B2B: pesquisa com usuários, arquitetura da informação e UX/UI.",
    "curriculo": "Currículo de Carlos Menezes, Product Designer em produtos financeiros e plataformas B2B, da investigação do problema ao acompanhamento da implementação.",
    "veloe": "Case Veloe: clientes não conseguiam ativar o adesivo pelo app e recorriam à central. Conduzi a investigação para entender onde o caminho se perdia.",
    "tesouro": "Case Tesouro Direto: com a B3 avaliando desativar o app em 2024, investiguei o que os investidores faziam por ele e o que perderiam sem esse canal.",
    "digio": "Case Digio One: testei a oferta do cartão Visa Signature e o portal de benefícios para entender se as pessoas percebiam o valor do novo cartão.",
}


def path_for(route: str) -> str:
    name, _, anchor = route.partition("#")
    name = SLUG.get(name, name)
    p = "/" if name in ("", "home") else f"/{name}/"
    return p + (f"#{anchor}" if anchor else "")


def block(src: str, start_pat: str, end_tag: str) -> tuple[int, int]:
    s = src.index(start_pat)
    e = src.index(end_tag, s) + len(end_tag)
    return s, e


def absolutize(html: str) -> str:
    html = re.sub(r'(href|src)="(assets/|favicon|apple-touch-icon|og-image)', r'\1="/\2', html)
    html = html.replace("url(assets/", "url(/assets/")
    # caminhos dentro de scripts e atributos de dados (ex.: 'assets/img/x.webp')
    html = re.sub(r"""(['"`(=])assets/""", r"\1/assets/", html)
    # demais candidatos de srcset (depois da vírgula)
    html = re.sub(r'srcset="[^"]*"', lambda m: m.group(0).replace(", assets/", ", /assets/"), html)
    return html


def rewrite_links(html: str) -> str:
    # links com data-go: o href passa a ser o endereço real
    def fix_tag(m):
        tag = m.group(0)
        go = re.search(r'data-go="([^"$]+)"', tag)
        if go:
            tag = re.sub(r'href="#/[^"]*"', f'href="{path_for(go.group(1))}"', tag)
        return tag
    html = re.sub(r"<a\b[^>]*>", fix_tag, html)
    # card gerado por JS na home (template literal)
    html = html.replace('href="#/${x.go}"', 'href="/${x.go}/"')
    # qualquer #/rota restante
    html = re.sub(r'href="#/([\w-]+)(#[\w-]+)?"', lambda m: f'href="{path_for(m.group(1) + (m.group(2) or ""))}"', html)
    return html


RUNTIME_TAIL = r"""
const SM = () => matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
function afterMount() {
  document.querySelectorAll('[data-nav]').forEach(a => {
    const on = (a.dataset.nav === 'curriculo' && cur === 'curriculo') || (a.dataset.nav === 'cases' && CASES.includes(cur));
    on ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current');
  });
  const io = new IntersectionObserver(es => es.forEach(x => x.isIntersecting && x.target.classList.add('is-in')), {rootMargin: '0px 0px -20% 0px'});
  document.querySelectorAll('.cm-contact').forEach(c => io.observe(c));
}

document.addEventListener('click', e => {
  const top = e.target.closest('[data-top]');
  if (top) {
    e.preventDefault();
    document.querySelector('.cm-sig')?.focus({preventScroll: true});
    history.replaceState(null, '', location.pathname + location.search);
    window.scrollTo({top: 0, behavior: SM()});
    return;
  }
  const cp = e.target.closest('[data-copy]');
  if (cp && cp.closest('.cm-contact')) {
    const out = cp.closest('.cm-contact').querySelector('.cm-copied');
    const ok = () => out.textContent = 'E-mail copiado.', fail = () => out.textContent = 'Não deu para copiar. O e-mail está logo abaixo.';
    try { navigator.clipboard.writeText(cp.dataset.copy).then(ok, fail); } catch (err) { fail(); }
    clearTimeout(window.__cmT); window.__cmT = setTimeout(() => out.textContent = '', 2600);
    return;
  }
  const t = e.target.closest('[data-theme-toggle]');
  if (t) { applyTheme(document.documentElement.dataset.theme === 'light' ? 'dark' : 'light'); return; }
  const a = e.target.closest('[data-go]');
  if (!a) return;
  const [name, anchor] = a.dataset.go.split('#');
  if ((name || 'home') !== cur) return; // outra página: o link segue o endereço real
  e.preventDefault();
  const el = anchor && document.getElementById(anchor);
  if (el) { el.focus({preventScroll: true}); el.scrollIntoView({behavior: SM(), block: 'start'}); history.replaceState(null, '', '#' + anchor); }
  else window.scrollTo({top: 0, behavior: SM()});
}, true);

{ const st = savedTheme(); if (st) applyTheme(st); else { document.documentElement.dataset.theme = matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'; paintToggles(); } }
afterMount();
// ampliador nas capturas usadas como evidência nos cases
if (CASES.includes(cur)) {
  let dz = document.querySelector('dialog.zoom');
  if (!dz) {
    dz = document.createElement('dialog'); dz.className = 'zoom'; dz.setAttribute('aria-label', 'Imagem ampliada');
    dz.innerHTML = '<button class="zoom__x" type="button" aria-label="Fechar">×</button><img alt=""><p class="zoom__c"></p>';
    document.body.appendChild(dz);
    dz.querySelector('.zoom__x').addEventListener('click', () => dz.close());
    dz.addEventListener('click', e => { if (e.target === dz) dz.close(); });
  }
  const zi = dz.querySelector('img'), zc = dz.querySelector('.zoom__c');
  const open = i => { zi.src = i.currentSrc || i.src; zi.alt = i.alt; zc.textContent = i.alt; dz.showModal(); };
  document.querySelectorAll('.shot > img, .shot .frame img, .shot2 img, .cf-shot img, .pw .frame img, .mom .frame img').forEach(i => {
    if (i.closest('[data-zoom], .pscroll, .phone.sc, button, [role=region][tabindex]:not(.scr3):not(.ins3)') || !i.alt || i.classList.contains('m')) return;
    if (+i.getAttribute('height') > 2.9 * +i.getAttribute('width')) return; // telas longas já rolam no próprio quadro
    const box = i.parentElement;
    if (getComputedStyle(box).position === 'static') box.style.position = 'relative';
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'zbtn'; b.setAttribute('aria-label', 'Ampliar: ' + i.alt); b.title = 'Ampliar';
    b.innerHTML = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M15.5 14h-.79l-.28-.27A6.47 6.47 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5Zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14Zm.5-7H9v2H7v1h2v2h1v-2h2V9h-2V7Z"/></svg>';
    b.addEventListener('click', e => { e.stopPropagation(); open(i); });
    i.classList.add('zimg'); i.addEventListener('click', () => open(i));
    box.appendChild(b);
  });
}
if (location.hash.length > 1) { const el = document.getElementById(location.hash.slice(1)); if (el) requestAnimationFrame(() => el.scrollIntoView({block: 'start'})); }
}
"""

HEAD_EARLY = """<script>
try{var t=localStorage.getItem('cm-theme');document.documentElement.dataset.theme=t||(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');}catch(e){}
</script>"""

LEGACY_REDIRECT = """<script>
(function(){var m=location.hash.match(/^#\\/(curriculo|veloe|tesouro|digioone|digio)(?:#([\\w-]+))?/);
if(m){location.replace('/'+(m[1]==='digio'?'digioone':m[1])+'/'+(m[2]?'#'+m[2]:''));return;}
if(/^#\\/home/.test(location.hash)){var a=location.hash.replace(/^#\\/home#?/,'');history.replaceState(null,'','/'+(a?'#'+a:''));}})();
</script>"""


def build(repo: Path, out: Path):
    src = (repo / "src" / "site.html").read_text(encoding="utf-8")
    head_end = src.index("</head>")
    head, body = src[:head_end], src[head_end:]

    titles = dict(re.findall(r'"(\w+)": \{"title": "([^"]+)"', body))
    runtime = body[body.index("<script>\n{\nconst PAGES"):]
    # mantém o início do runtime (tema e ícones) até antes de unmount()
    runtime_head = runtime[: runtime.index("function unmount()")]
    runtime_head = runtime_head.replace("const app = document.getElementById('app');\nlet cur = null, listeners = [];", "")


    for r in ROUTES:
        h = head
        title, desc, url = titles[r], DESCRIPTIONS[r], SITE + path_for(r)
        assert len(desc) <= 160, (r, len(desc))
        h = re.sub(r"<title>[^<]*</title>", f"<title>{title}</title>", h)
        h = re.sub(r'(<meta name="description" content=")[^"]*', rf"\g<1>{desc}", h)
        h = re.sub(r'(<meta property="og:description" content=")[^"]*', rf"\g<1>{desc}", h)
        h = re.sub(r'(<meta property="og:title" content=")[^"]*', rf"\g<1>{title}", h)
        h = re.sub(r'(<meta property="og:url" content=")[^"]*', rf"\g<1>{url}", h)
        h = re.sub(r'(<link rel="canonical" href=")[^"]*', rf"\g<1>{url}", h)
        if r != "home":
            h = h.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">')
        # só o CSS da página atual
        def keep_style(m):
            return m.group(0).replace(' media="not all"', "") if m.group(1) == r else ""
        h = re.sub(r'<style data-page="(\w+)" media="not all">.*?</style>\n?', keep_style, h, flags=re.S)
        h = h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + HEAD_EARLY + ("\n" + LEGACY_REDIRECT if r == "home" else ""), 1)

        ts, te = block(body, f'<template id="tpl-{r}">', "</template>")
        content = body[ts:te][len(f'<template id="tpl-{r}">'):-len("</template>")]
        js_s = body.index(f'<script type="text/plain" id="js-{r}">')
        js_e = body.index("</script>", js_s)
        page_js = body[js_s + len(f'<script type="text/plain" id="js-{r}">'):js_e]

        runtime_js = runtime_head.replace("<script>\n{\n", "<script>\n{\n" + f"const cur = '{SLUG.get(r, r)}';\n") + RUNTIME_TAIL
        runtime_js = runtime_js.replace("const PAGES =", "const CASES = ['veloe', 'tesouro', 'digioone'];\nconst PAGES =", 1)

        page = (h + "</head>\n<body>\n<div id=\"app\">" + content + "</div>\n"
                + "<script>\n" + page_js + "\n</script>\n" + runtime_js + "</script>\n</body>\n</html>\n")
        for old, new in SLUG.items():
            page = page.replace(f'data-go="{old}"', f'data-go="{new}"').replace(f'go:"{old}"', f'go:"{new}"')
        page = absolutize(rewrite_links(page))
        dest = out / ("index.html" if r == "home" else f"{SLUG.get(r, r)}/index.html")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page, encoding="utf-8")
        print(f"{dest.relative_to(out)}: {len(page)//1024} KB, h1={page.count('<h1')}, desc={len(desc)}")

    urls = "\n".join(f"  <url><loc>{SITE}{path_for(r)}</loc></url>" for r in ROUTES)
    (out / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    build(root, root)
