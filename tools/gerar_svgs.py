"""
Gera as imagens SVG do README do perfil (banner, cards de projeto, stack e botões).

As fontes (Permanent Marker e Space Grotesk, licença OFL) vão embutidas e reduzidas
aos caracteres usados, porque o GitHub exibe SVG como <img> e não carrega fontes externas.

Uso: python tools/gerar_svgs.py   (lê as fontes e o avatar de tools/fonte/)
"""
import base64
import io
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
FONTE = RAIZ / "tools" / "fonte"
SAIDA = RAIZ / "assets"

BG, PANEL, PANEL2, WHITE, TEXT2, MUTED = "#090a0f", "#13151e", "#1b1d28", "#f8f7f2", "#cfced8", "#9a9aa6"
LIME, PURPLE, PURPLE2, CYAN, CORAL = "#d7ff28", "#762cff", "#a25bff", "#2ecbff", "#ff7358"
SANS = "'SG', 'Segoe UI', Helvetica, Arial, sans-serif"
HAND = "'PM', 'Segoe UI', sans-serif"

USADO = {"PM": set(), "SG4": set(), "SG5": set(), "SG7": set()}


def t(texto, fonte):
    USADO[fonte] |= set(texto)
    return escape(texto)


def fonte_b64(arquivo, chars):
    f = TTFont(FONTE / arquivo)
    opts = subset.Options()
    opts.flavor = "woff2"
    s = subset.Subsetter(opts)
    s.populate(text="".join(chars) + " ")
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def estilos(fontes):
    mapa = {"PM": ("PM", "permanent-marker-latin-400-normal.woff2", 400),
            "SG4": ("SG", "space-grotesk-latin-400-normal.woff2", 400),
            "SG5": ("SG", "space-grotesk-latin-500-normal.woff2", 500),
            "SG7": ("SG", "space-grotesk-latin-700-normal.woff2", 700)}
    css = ""
    for k in fontes:
        fam, arq, peso = mapa[k]
        css += (f"@font-face{{font-family:'{fam}';font-weight:{peso};"
                f"src:url(data:font/woff2;base64,{fonte_b64(arq, USADO[k])}) format('woff2')}}")
    return f"<style>{css}</style>"


def avatar_b64(largura):
    im = Image.open(FONTE / "avatar-marcelo-480.webp")
    im = im.resize((largura, int(im.height * largura / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=82)
    return base64.b64encode(buf.getvalue()).decode(), im.height


def salvar(nome, svg):
    (SAIDA / nome).parent.mkdir(parents=True, exist_ok=True)
    (SAIDA / nome).write_text(svg, encoding="utf-8")
    print(f"{nome}: {len(svg) / 1024:.0f} KB")


# ---------------------------------------------------------------- banner
def banner():
    W, H = 1200, 420
    av, av_h = avatar_b64(330)
    corpo = f"""
  <rect width="{W}" height="{H}" rx="28" fill="{BG}"/>
  <path d="M0 28 Q0 0 28 0 H640 L330 {H} H28 Q0 {H} 0 {H - 28} Z" fill="{PURPLE}" opacity=".95"/>
  <circle cx="955" cy="240" r="185" fill="{PANEL2}"/>
  <circle cx="955" cy="240" r="196" fill="none" stroke="{LIME}" stroke-width="2" stroke-dasharray="6 10" opacity=".7">
    <animateTransform attributeName="transform" type="rotate" from="0 955 240" to="360 955 240" dur="60s" repeatCount="indefinite"/>
  </circle>
  <image href="data:image/webp;base64,{av}" x="{955 - 165}" y="{H - av_h + 20}" width="330" height="{av_h}"/>
  <text x="64" y="158" font-family="{HAND}" font-size="104" fill="{WHITE}" letter-spacing="2">{t("MARCELO", "PM")}</text>
  <text x="70" y="226" font-family="{HAND}" font-size="54" fill="{WHITE}" letter-spacing="2">{t("VITOR", "PM")}</text>
  <path d="M70 252 L470 242 L462 256 L66 262 Z" fill="{LIME}"/>
  <text x="70" y="312" font-family="{SANS}" font-weight="700" font-size="27" fill="{WHITE}">{t("Analista Sênior de Inteligência de Mercado", "SG7")}</text>
  <text x="70" y="350" font-family="{SANS}" font-weight="500" font-size="21" fill="{LIME}">{t("BI · Engenharia de dados · Agentes de IA", "SG5")}</text>
  <g transform="translate(1085 330) rotate(7)">
    <ellipse cx="0" cy="0" rx="88" ry="40" fill="{LIME}" stroke="{BG}" stroke-width="3"/>
    <text x="0" y="-5" text-anchor="middle" font-family="{HAND}" font-size="17" fill="#14151c">{t("Dados com", "PM")}</text>
    <text x="0" y="17" text-anchor="middle" font-family="{HAND}" font-size="17" fill="#14151c">{t("personalidade", "PM")}</text>
  </g>"""
    return W, H, corpo, ["PM", "SG5", "SG7"]


# ---------------------------------------------------------------- cards
PROJETOS = [
    ("olist", LIME, "ESTUDO DE CASO · E-COMMERCE", "Olist: reativação e atrasos",
     "4,29 → 1,94", "nota média quando a entrega atrasa mais de 2 dias",
     "Segmentação RFM de 93 mil clientes para priorizar reativação.", ["SQL", "Python", "Power BI"]),
    ("ecommerce", CORAL, "ESTUDO DE CASO · RECEITA", "Onde a receita do e-commerce escapa",
     "46%", "da queda de junho veio de só duas categorias",
     "ETL auditado sobre 99 mil pedidos reais, com painel publicado.", ["Python", "pandas", "Plotly"]),
    ("b2b", CYAN, "ESTUDO DE CASO · VENDAS B2B", "Dashboard comercial B2B",
     "82%", "do pipeline está parado além do maior ciclo de venda",
     "Star Schema, SQL e DAX sobre 8.800 oportunidades de CRM.", ["Power BI", "DAX", "SQL"]),
    ("corpbrain", PURPLE2, "PRODUTO · IA GENERATIVA", "CorpBrain AI",
     "RAG", "chat com IA sobre os documentos da empresa",
     "Categorias, permissões e analytics de perguntas sem resposta.", ["Node.js", "Express", "SQLite"]),
    ("agente", LIME, "AGENTE DE IA · TEXT-TO-SQL", "AI Data Analyst Agent",
     "20", "perguntas com gabarito para medir o acerto do agente",
     "Duas travas impedem a IA de alterar ou apagar dados.", ["Python", "LLM", "SQLite"]),
    ("fiis", CORAL, "APP · INVESTIMENTOS", "Dashboard de FIIs",
     "DY", "dividendos, cotações e rendimento de uma carteira",
     "Painel interativo com dados de mercado da B3.", ["Streamlit", "Plotly", "yfinance"]),
]


def card(p):
    _, cor, kicker, titulo, numero, legenda, linha, tags = p
    W, H = 600, 300
    x_tag, chips = 32, ""
    for tg in tags:
        w = 18 + len(tg) * 9.2
        chips += (f'<rect x="{x_tag}" y="244" width="{w:.0f}" height="30" rx="15" fill="{PANEL2}" stroke="#2b2e3c"/>'
                  f'<text x="{x_tag + w / 2:.0f}" y="264" text-anchor="middle" font-family="{SANS}" font-weight="500" '
                  f'font-size="14" fill="{TEXT2}">{t(tg, "SG5")}</text>')
        x_tag += w + 8
    corpo = f"""
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="22" fill="{PANEL}" stroke="#262938" stroke-width="2"/>
  <rect x="1" y="1" width="8" height="{H - 2}" rx="4" fill="{cor}"/>
  <text x="32" y="44" font-family="{SANS}" font-weight="700" font-size="13" fill="{cor}" letter-spacing="1.5">{t(kicker, "SG7")}</text>
  <text x="32" y="80" font-family="{SANS}" font-weight="700" font-size="25" fill="{WHITE}">{t(titulo, "SG7")}</text>
  <text x="32" y="150" font-family="{HAND}" font-size="50" fill="{cor}">{t(numero, "PM")}</text>
  <text x="32" y="182" font-family="{SANS}" font-weight="500" font-size="17" fill="{TEXT2}">{t(legenda, "SG5")}</text>
  <text x="32" y="214" font-family="{SANS}" font-weight="400" font-size="15" fill="{MUTED}">{t(linha, "SG4")}</text>
  <text x="{W - 32}" y="44" text-anchor="end" font-family="{SANS}" font-weight="700" font-size="16" fill="{MUTED}">↗</text>
  {chips}"""
    USADO["SG7"].add("↗")
    return W, H, corpo, ["PM", "SG4", "SG5", "SG7"]


# ---------------------------------------------------------------- stack
GRUPOS = [
    ("Dados & engenharia", LIME, ["SQL", "PySpark", "Databricks", "Delta Lake", "Oracle"]),
    ("Análise & BI", CYAN, ["Power BI", "DAX", "Python", "pandas", "Streamlit"]),
    ("Automação & IA", PURPLE2, ["Agentes de IA", "RAG", "n8n", "Power Automate", "Logic Apps"]),
]


def stack():
    W, H = 1200, 190
    corpo = f'<rect width="{W}" height="{H}" rx="22" fill="{PANEL}" stroke="#262938" stroke-width="2"/>'
    for i, (nome, cor, itens) in enumerate(GRUPOS):
        y = 52 + i * 50
        corpo += (f'<circle cx="40" cy="{y - 6}" r="6" fill="{cor}"/>'
                  f'<text x="58" y="{y}" font-family="{SANS}" font-weight="700" font-size="17" fill="{WHITE}">'
                  f'{t(nome, "SG7")}</text>')
        x = 270
        for it in itens:
            w = 26 + len(it) * 9.6
            corpo += (f'<rect x="{x}" y="{y - 24}" width="{w:.0f}" height="34" rx="17" fill="{PANEL2}" stroke="{cor}" '
                      f'stroke-opacity=".45"/><text x="{x + w / 2:.0f}" y="{y - 1}" text-anchor="middle" '
                      f'font-family="{SANS}" font-weight="500" font-size="16" fill="{TEXT2}">{t(it, "SG5")}</text>')
            x += w + 10
    return W, H, corpo, ["SG5", "SG7"]


# ---------------------------------------------------------------- botões
BOTOES = [("linkedin", "LinkedIn", LIME, "#14151c"), ("portfolio", "Portfólio", PURPLE, WHITE),
          ("email", "E-mail", PANEL2, WHITE)]


def botao(b):
    _, rotulo, fundo, cor = b
    W, H = 220, 56
    corpo = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="28" fill="{fundo}" stroke="#2b2e3c" stroke-width="2"/>'
             f'<text x="{W / 2}" y="36" text-anchor="middle" font-family="{SANS}" font-weight="700" font-size="19" '
             f'fill="{cor}">{t(rotulo + "  ↗", "SG7")}</text>')
    return W, H, corpo, ["SG7"]


def svg(W, H, corpo, fontes, titulo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="{escape(titulo)}"><title>{escape(titulo)}</title>{estilos(fontes)}{corpo}</svg>')


if __name__ == "__main__":
    # 1ª passada registra os caracteres usados; 2ª gera com as fontes reduzidas
    itens = [("banner.svg", banner, None, "Marcelo Vitor · Analista Sênior de Inteligência de Mercado")]
    itens += [(f"cards/{p[0]}.svg", card, p, p[3]) for p in PROJETOS]
    itens += [("stack.svg", stack, None, "Stack de tecnologias")]
    itens += [(f"botoes/{b[0]}.svg", botao, b, b[1]) for b in BOTOES]
    for nome, f, arg, _ in itens:
        f(arg) if arg else f()
    for nome, f, arg, titulo in itens:
        W, H, corpo, fontes = f(arg) if arg else f()
        salvar(nome, svg(W, H, corpo, fontes, titulo))
