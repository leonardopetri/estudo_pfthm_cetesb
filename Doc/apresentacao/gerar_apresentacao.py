"""Monta a apresentação (PPTX, 14 slides) e o roteiro de estudo (Markdown).

Conteúdo derivado de `Doc/RESUMO_ARTIGO.md`, `Doc/METODOLOGIA_E_VALIDACAO.md`,
`Doc/RESULTADOS_VALIDACAO.md`, `Doc/TUTORIAL_REPRODUCAO.md`, `Doc/EQUIVALENCIA_PIPELINE.md`,
`Doc/USO_EQUACOES_1_E_2_IPT.md`, `Doc/RECALIBRACAO_EQUACAO2_IPT.md`,
`Doc/pipeline/MODELOS_IPT_COD.md`, `Doc/pipeline/RECALIBRACAO_PFTHM.md` e do código do repositório.
As figuras vêm de `gerar_figuras.py` (artefatos locais reais).

Uso:
  python Doc/apresentacao/gerar_figuras.py
  python Doc/apresentacao/gerar_apresentacao.py
"""
from pathlib import Path
import re

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from roteiro_conteudo import ROTEIRO

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIG = HERE / "figuras"
MAPA = ROOT / "resultados_recalibracao" / "pfthm_recal_20261119T221745Z" / "mapa_recalibrado.png"
PPTX = HERE / "Apresentacao_CETESB_PFTHM.pptx"
MD = HERE / "ROTEIRO_APRESENTACAO.md"

NAVY, TEAL, ORANGE, GOLD = RGBColor(0x1F, 0x3A, 0x5F), RGBColor(0x2A, 0x9D, 0x8F), RGBColor(0xE7, 0x6F, 0x51), RGBColor(0xE9, 0xC4, 0x6A)
GRAY, LIGHT, DARK, WHITE = RGBColor(0x6C, 0x75, 0x7D), RGBColor(0xF1, 0xF4, 0xF7), RGBColor(0x21, 0x25, 0x29), RGBColor(0xFF, 0xFF, 0xFF)
PALE_TEAL, PALE_ORANGE, PALE_GOLD, PALE_NAVY = RGBColor(0xDF, 0xF1, 0xEE), RGBColor(0xFB, 0xE4, 0xDD), RGBColor(0xFB, 0xF1, 0xD6), RGBColor(0xE1, 0xE8, 0xF0)
FONT = "Calibri"
W, H = 13.333, 7.5
TOTAL = 14
RODAPE = "CETESB/InfoÁguas 2010–2026 · base 2026-11-17-v4-ipt-cod · recalibração pfthm_recal_20261119T221745Z"


# ----------------------------------------------------------------------------- helpers
def _runs(paragraph, text, size, color, bold=False, italic=False):
    """Suporta **negrito** e `código` dentro do texto."""
    for part in re.split(r"(\*\*.+?\*\*|`.+?`)", text):
        if not part:
            continue
        run = paragraph.add_run()
        if part.startswith("**"):
            run.text, run.font.bold = part[2:-2], True
        elif part.startswith("`"):
            run.text, run.font.name = part[1:-1], "Consolas"
            run.font.bold = bold
        else:
            run.text, run.font.bold = part, bold
        if not run.font.name:
            run.font.name = FONT
        run.font.size = Pt(size if not part.startswith("`") else size - 1)
        run.font.color.rgb = color
        run.font.italic = italic
    return paragraph


def add_text(slide, x, y, w, h, text, size=14, color=DARK, bold=False, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, italic=False, line_spacing=1.05):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    lines = text if isinstance(text, list) else [text]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        _runs(p, line, size, color, bold=bold, italic=italic)
    return box


def add_bullets(slide, x, y, w, h, items, size=14, color=DARK, space_after=6, line_spacing=1.03):
    """items: str (nível 0) ou (nível, str). Níveis 0/1 usam marcadores diferentes."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, item in enumerate(items):
        level, text = item if isinstance(item, tuple) else (0, item)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after if level == 0 else space_after - 2)
        p.line_spacing = line_spacing
        marker = "•  " if level == 0 else "        –  "
        _runs(p, marker + text, size if level == 0 else size - 1.5, color)
    return box


def add_rect(slide, x, y, w, h, fill, line=None, rounded=True, radius=0.06, dash=None, line_width=1.0):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        shape.adjustments[0] = radius
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_width)
        if dash:
            shape.line.dash_style = dash
    shape.shadow.inherit = False
    shape.text_frame.margin_left = shape.text_frame.margin_right = Inches(0.08)
    shape.text_frame.margin_top = shape.text_frame.margin_bottom = Inches(0.05)
    return shape


def add_box(slide, x, y, w, h, title, body=None, fill=LIGHT, title_color=NAVY, body_color=DARK,
            title_size=13, body_size=11.5, line=None, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, dash=None):
    shape = add_rect(slide, x, y, w, h, fill, line=line, dash=dash)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    first = True
    if title:
        p = tf.paragraphs[0]
        p.alignment = align
        _runs(p, title, title_size, title_color, bold=True)
        first = False
    for line_text in (body or []):
        q = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        q.alignment = align
        q.space_before = Pt(2)
        _runs(q, line_text, body_size, body_color)
    return shape


def add_arrow(slide, x, y, w, h, color=GRAY, direction="right"):
    kind = MSO_SHAPE.RIGHT_ARROW if direction == "right" else MSO_SHAPE.DOWN_ARROW
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def add_picture_fit(slide, path, x, y, max_w, max_h, align="center"):
    with Image.open(path) as img:
        ratio = img.width / img.height
    w, h = max_w, max_w / ratio
    if h > max_h:
        h, w = max_h, max_h * ratio
    dx = (max_w - w) / 2 if align == "center" else 0
    return slide.shapes.add_picture(str(path), Inches(x + dx), Inches(y), Inches(w), Inches(h))


def add_table(slide, x, y, w, rows, col_widths, header_fill=NAVY, size=11, row_h=0.32, zebra=True,
              bold_first_col=False, header_size=None, highlight_rows=()):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    table = shape.table
    table.first_row = True
    table.horz_banding = False
    for i, cw in enumerate(col_widths):
        table.columns[i].width = Inches(cw)
    for r, row in enumerate(rows):
        table.rows[r].height = Inches(row_h)
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = header_fill
            elif r in highlight_rows:
                cell.fill.fore_color.rgb = PALE_TEAL
            else:
                cell.fill.fore_color.rgb = LIGHT if (zebra and r % 2 == 0) else WHITE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            _runs(p, str(value), (header_size or size) if r == 0 else size,
                  WHITE if r == 0 else DARK, bold=(r == 0) or (bold_first_col and c == 0) or (r in highlight_rows))
    return shape


def add_kpi(slide, x, y, w, h, value, label, fill=NAVY, value_color=WHITE, label_color=WHITE, value_size=24, label_size=10.5):
    shape = add_rect(slide, x, y, w, h, fill, radius=0.12)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _runs(p, value, value_size, value_color, bold=True)
    q = tf.add_paragraph()
    q.alignment = PP_ALIGN.CENTER
    _runs(q, label, label_size, label_color)
    return shape


def new_slide(prs, number, title, section, fonte=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(slide, 0, 0, W, 1.02, NAVY, rounded=False)
    add_rect(slide, 0, 1.02, W, 0.05, TEAL, rounded=False)
    add_text(slide, 0.45, 0.14, 10.6, 0.8, title, size=25, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, 10.6, 0.3, 2.45, 0.45, section.upper(), size=10.5, color=GOLD, bold=True, align=PP_ALIGN.RIGHT,
             anchor=MSO_ANCHOR.MIDDLE)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(7.06), Inches(W - 0.9), Inches(0.012))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0xC9, 0xD1, 0xD9)
    line.line.fill.background()
    line.shadow.inherit = False
    add_text(slide, 0.45, 7.1, 10.3, 0.3, RODAPE, size=8.5, color=GRAY)
    add_text(slide, 11.6, 7.1, 1.3, 0.3, f"{number} / {TOTAL}", size=9, color=GRAY, align=PP_ALIGN.RIGHT)
    if fonte:
        add_text(slide, 0.45, 6.78, 12.4, 0.28, "Fonte: " + fonte, size=8.5, color=GRAY, italic=True)
    return slide


def set_notes(slide, number):
    item = ROTEIRO[number - 1]
    text = [f"SLIDE {number} — {item['titulo']}  (tempo sugerido: {item['tempo']})", "", "FALA:"]
    text += item["fala"]
    text += ["", "PARA ESTUDAR:"] + [f"- {b}" for b in item["estudo"]]
    if item.get("perguntas"):
        text += ["", "PERGUNTAS PROVÁVEIS:"] + [f"P: {q}  R: {a}" for q, a in item["perguntas"]]
    slide.notes_slide.notes_text_frame.text = "\n".join(text)


# ----------------------------------------------------------------------------- slides
def slide_01(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(slide, 0, 0, W, H, NAVY, rounded=False)
    add_rect(slide, 0, 5.05, W, 0.06, TEAL, rounded=False)
    add_text(slide, 0.7, 0.75, 11.9, 0.45, "CETESB / InfoÁguas · 2010–2026 · 659 pontos de monitoramento", size=14, color=GOLD, bold=True)
    add_text(slide, 0.7, 1.25, 11.9, 1.9,
             "Qualidade de águas superficiais em São Paulo: extração automatizada, tratamento auditável e recalibração do modelo de potencial de formação de trialometanos (PFTHM)",
             size=30, color=WHITE, bold=True, line_spacing=1.08)
    add_text(slide, 0.7, 3.35, 11.9, 1.2,
             ["Contextualização → extração → tratamento e transformações → treinamento (recalibração PFTHM–COD) → conclusões",
              "Apresentação técnica do pipeline, dos resultados e dos limites de interpretação"],
             size=15, color=RGBColor(0xDC, 0xE3, 0xEA), line_spacing=1.2)
    kpis = [("659", "pontos / arquivos XLSX"), ("1.700.130", "medições"), ("39.750", "coletas (ponto, data, hora)"),
            ("22", "UGRHIs · 406 parâmetros"), ("5.597", "pares COD–PFTHM na recalibração")]
    x = 0.7
    for value, label in kpis:
        add_kpi(slide, x, 5.4, 2.3, 1.1, value, label, fill=RGBColor(0x2B, 0x4C, 0x75), value_size=22, label_size=10)
        x += 2.42
    add_text(slide, 0.7, 6.75, 11.9, 0.4,
             "Versões dos artefatos: base `2026-11-17-v4-ipt-cod` · recalibração `pfthm_recal_20261119T221745Z` · verificação `verificar_conclusoes.py` 64/64",
             size=10, color=RGBColor(0xB8, 0xC4, 0xD0))
    set_notes(slide, 1)


def slide_02(prs):
    slide = new_slide(prs, 2, "Contextualização: o problema e os objetivos", "Contextualização",
                      "Doc/RESUMO_ARTIGO.md (seções 1, 2.6 e 4.3); RT IPT 125967-205 (2012); Portaria GM/MS nº 888/2021")
    add_text(slide, 0.5, 1.25, 6.4, 0.4, "Por que PFTHM?", size=16, color=TEAL, bold=True)
    add_bullets(slide, 0.5, 1.7, 6.4, 3.6, [
        "A **cloração** da água bruta reage com a matéria orgânica natural e forma **trialometanos (THM)**; padrão de potabilidade: **100 µg/L** de THM total (Portaria GM/MS nº 888/2021).",
        "O InfoÁguas monitora o **manancial**: não há THM de água tratada na base. O indicador disponível é o **PFTHM — potencial de formação de THM**: ensaio com cloração em excesso, tempo de contato prolongado e condições padronizadas.",
        "PFTHM é, portanto, o **teto de precursores** da água bruta, não a concentração de THM na rede de distribuição.",
        "Em 2012 o IPT (RT 125967-205, projeto OLGA) ajustou **equações PFTHM = f(COD)** em dois pontos (ANOR02300 e ARPE02800) e modelos logísticos de risco — a referência histórica que este trabalho revisita.",
    ], size=13.5)
    add_box(slide, 0.5, 5.45, 6.4, 1.2, "Limite de leitura que acompanha toda a apresentação",
            ["PFTHM ≠ THM na torneira. O THM efetivo depende da remoção de precursores na ETA, do desinfetante, do pH, da temperatura e do tempo na rede."],
            fill=PALE_ORANGE, title_color=ORANGE, body_size=11.5)
    add_text(slide, 7.25, 1.25, 5.6, 0.4, "Objetivos do trabalho", size=16, color=TEAL, bold=True)
    goals = [
        ("1", "Construir uma **base auditável 2010–2026** do InfoÁguas (CETESB) para todo o estado de São Paulo."),
        ("2", "Tratar **censura e unidades** e derivar índices (IET, triagem CONAMA) **sem imputação**."),
        ("3", "Avaliar as **equações históricas do IPT** fora da amostra (pós-2012 e em outros pontos)."),
        ("4", "**Recalibrar** a relação PFTHM–COD com protocolo de validação **fixado antes do ajuste**."),
        ("5", "**Publicar** (Azure SQL) e **visualizar** (mapa) com verificação automatizada e reprodutível."),
    ]
    y = 1.72
    for number, text in goals:
        add_kpi(slide, 7.25, y, 0.55, 0.78, number, "", fill=NAVY, value_size=18)
        add_box(slide, 7.9, y, 4.95, 0.78, "", [text], fill=LIGHT, body_size=12, anchor=MSO_ANCHOR.MIDDLE)
        y += 0.9
    set_notes(slide, 2)


def slide_03(prs):
    slide = new_slide(prs, 3, "Fontes de dados e arquitetura da solução", "Arquitetura",
                      "Doc/TUTORIAL_REPRODUCAO.md; Doc/EQUIVALENCIA_PIPELINE.md; scripts na raiz do repositório")
    cols = [
        (0.5, "1 · AQUISIÇÃO", TEAL, PALE_TEAL, [
            ("InfoÁguas (CETESB) — portal web autenticado", "`scraper_infoaguas.py` (Playwright) + `baixar_todas_ugrhis.py` → 659 XLSX (1 por ponto) + manifestos `.download.json` com SHA-256"),
            ("ANA / SNIRH — Atlas Águas (ArcGIS REST)", "`integrar_ana_etas.py` → 503 captações superficiais em SP e 544 relações CETESB–ETA candidatas (≤ 15 km)"),
            ("Relatório IPT 125967-205 (2012)", "Equações PFTHM–COD, reta PFTHM→THM e limiares históricos (400 µg/L)"),
        ]),
        (4.78, "2 · TRATAMENTO E MODELAGEM", NAVY, PALE_NAVY, [
            ("`reprocessar_local.py` + `pipeline_cetesb.py`", "Leitura por ponto em paralelo; censura, unidades, pivot wide 39.750 × 568, N total, IET, IQA experimental, triagem CONAMA, equações IPT"),
            ("`avaliar_modelos_ipt.py`", "Métricas pós-2012 das equações históricas (ponto original × transferência)"),
            ("`recalibrar_pfthm.py` → `modelo_pfthm_mapa.py`", "Partição por hash + cortes temporais; OLS; seleção por validação; inferência congelada no mapa"),
        ]),
        (9.06, "3 · PUBLICAÇÃO E VERIFICAÇÃO", ORANGE, PALE_ORANGE, [
            ("Artefatos locais", "`resultados_v2/` (Parquet), `cache_mapa_sp.parquet`, `manifesto.json` (hashes, totais, versão)"),
            ("Azure SQL (`dbo`)", "`publicar_resultados_sql.py`: 6 tabelas + `predicoes_pfthm_recalibradas` via staging → conferência → troca transacional"),
            ("`app_mapa_sp.py` (Flask + Leaflet)", "Camada padrão “PFTHM medido ou recalibrado”; snapshots por período; IPT histórico como comparação"),
        ]),
    ]
    for x, header, color, pale, items in cols:
        add_box(slide, x, 1.3, 3.75, 0.5, header, fill=color, title_color=WHITE, title_size=12.5, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        y = 1.9
        for title, body in items:
            add_box(slide, x, y, 3.75, 1.32, title, [body], fill=pale, title_size=11.5, body_size=10.5)
            y += 1.42
    for x in (4.3, 8.58):
        add_arrow(slide, x, 3.75, 0.42, 0.5, color=GRAY)
    add_box(slide, 0.5, 6.2, 12.3, 0.52,
            "Verificação transversal:  `test_validacao.py` (30 testes) · `validar_equivalencia.py` (leitores, Parquet × SQL) · `verificar_conclusoes.py` (64 checagens) · hashes SHA-256 de fontes e scripts",
            fill=LIGHT, title_color=NAVY, title_size=11, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
    set_notes(slide, 3)


def slide_04(prs):
    slide = new_slide(prs, 4, "Extração automatizada do InfoÁguas (CETESB)", "Extração",
                      "scraper_infoaguas.py; baixar_todas_ugrhis.py; Doc/METODOLOGIA_E_VALIDACAO.md (seção Extração)")
    add_bullets(slide, 0.5, 1.2, 6.2, 1.85, [
        "**Playwright/Chromium**: login, leitura do catálogo de pontos (`/Monitoramento`), filtro por **UGRHI (01–22)**, município, sistema ou código de ponto.",
        "Por ponto: `POST MonitoramentoModal` + `GET Download`; período dividido em **janelas ≤ 5 anos** (limite do servidor) e mesclado em **1 XLSX por ponto**.",
        "Ritmo controlado: 1,5 s entre requisições, até 3 tentativas com re-login; pausa de 3–6 min após 3 falhas seguidas; aborta após 8.",
    ], size=12.5, space_after=4)
    add_bullets(slide, 6.85, 1.2, 6.0, 1.85, [
        "**Validação de cada download**: ponto, intervalo de datas e estrutura tabular; só mensagens explícitas do portal contam como “sem dados” — erro HTTP ou texto ambíguo ⇒ nova tentativa.",
        "**Manifesto** `.download.json` com SHA-256, janelas e data; **gravação atômica** (`.partial` → `os.replace`); arquivo antigo preservado até o substituto ser validado; execução **retomável**.",
        "Orquestração: `baixar_todas_ugrhis.py` percorre as 22 UGRHIs com pausas aleatórias (30–180 s) e log em `logs/`.",
    ], size=12.5, space_after=4)
    add_picture_fit(slide, FIG / "fig_cobertura.png", 0.5, 3.12, 12.3, 3.62)
    set_notes(slide, 4)


def slide_05(prs):
    slide = new_slide(prs, 5, "Dados brutos: estrutura e regras de integridade", "Extração → Tratamento",
                      "pipeline_cetesb.py (clean_raw_frame, prepare_measurements); consolidar_brutos_excel.py (fast_read_cetesb_xlsx); reprocessar_local.py")
    add_text(slide, 0.5, 1.2, 6.0, 0.4, "Formato longo: 1 linha por medição, 26 colunas", size=15, color=TEAL, bold=True)
    rows = [
        ("Campo (bruto)", "Exemplo (ABAN02790, 26/07/2016 09:40)"),
        ("Código Ponto · Cod_Interaguas", "ABAN02790 · 2592"),
        ("Data Coleta · Hora Coleta", "26/07/2016 · 09:40"),
        ("Parâmetro · Tipo Parâmetro", "Chuvas nas últimas 24h · 01- Campo"),
        ("Sinal · Valor · Unidade", "(vazio) · Não · Adimensional"),
        ("Sistema Hídrico · Tipo", "Córrego Água Branca · Rio (Lótico)"),
        ("CLASSE · UGRHI · Município", "Classe 2 · 13 - Tietê/Jacaré · Itirapina"),
        ("Latitude · Longitude (GMS) · Altitude", "22 13 53 · 47 51 11 · 725 m"),
        ("Captação · Status · Operação", "N · Inativo · 25/07/2016 –"),
    ]
    add_table(slide, 0.5, 1.65, 6.0, rows, [2.7, 3.3], size=10.5, row_h=0.34, bold_first_col=True)
    add_text(slide, 0.5, 4.85, 6.0, 1.9, [
        "Chave de coleta: (ponto, data, hora). **406 parâmetros distintos** em 17 anos; coordenadas convertidas de GMS para decimal (hemisfério sul/oeste ⇒ negativos).",
        "Leitor rápido (XML do XLSX) e leitor pandas produzem resultados **idênticos** nos 659 arquivos (1.700.130 medições).",
    ], size=11.5, color=DARK)
    add_text(slide, 6.85, 1.2, 6.0, 0.4, "Regras: interromper em vez de agregar silenciosamente", size=15, color=TEAL, bold=True)
    add_bullets(slide, 6.85, 1.65, 6.0, 4.9, [
        "**Unicidade** por ponto/data/hora/parâmetro — duplicidade interrompe o processamento; nenhuma média implícita.",
        "**Datas inválidas** interrompem a leitura; **hora ausente** é preservada como nula (não é inventada).",
        "**Unidades incompatíveis** para o mesmo parâmetro (dentro e entre pontos) interrompem.",
        "Ensaios de mutagenicidade **TA98/TA100 com e sem S9** viram variáveis distintas (colidiam após a normalização dos nomes).",
        "Períodos do mesmo ponto são processados juntos (estatísticas, defasagens).",
        "**Manifesto** por execução: SHA-256 de cada XLSX e dos 3 scripts, totais, unidades e versão; os XLSX originais **nunca são modificados**.",
        "Substituição dos artefatos só após todas as verificações; versões anteriores ficam em `*.backup_<data>`.",
    ], size=12.5, space_after=5)
    set_notes(slide, 5)


def slide_06(prs):
    slide = new_slide(prs, 6, "Tratamento: valores censurados e padronização de unidades", "Tratamento",
                      "pipeline_cetesb.py (prepare_measurements, build_features_resumo_parametros); Doc/METODOLOGIA_E_VALIDACAO.md")
    add_text(slide, 0.5, 1.2, 7.9, 0.4, "Censura (limites de quantificação)", size=15, color=TEAL, bold=True)
    add_bullets(slide, 0.5, 1.62, 7.9, 2.75, [
        "Cada medição preserva **valor original, qualificador** (`=`, `<`, `<=`, `>`, `>=`), **unidade original, limite numérico e unidade padronizada**.",
        "**34,9 %** das 1,7 milhão de medições são censuradas inferiormente (abaixo do LQ).",
        "Padrão: estatísticas, índices e modelos usam **apenas medições exatas** (`=`). “< 0,05” **não** vira 0,025; “> 6” **não** vira 6.",
        "`--censor-factor` é opcional, explícito e exploratório; **não** é usado no estudo THM nem nas tabelas publicadas.",
        "Resumo por parâmetro reporta n total, n usado, censura inferior/superior e método; desvio padrão indeterminado com n < 2.",
    ], size=12.5, space_after=4)
    add_text(slide, 0.5, 4.45, 7.9, 0.4, "Unidades", size=15, color=TEAL, bold=True)
    add_bullets(slide, 0.5, 4.87, 7.9, 1.9, [
        "Concentrações mássicas (ng/L, µg/L, mg/L, g/L) → **mg/L**; exceções mantidas em **µg/L**: PFTHM, clorofila-a e feofitina-a.",
        "Condutividade **mS/cm → µS/cm** (× 1.000). Unidades microbiológicas/ecotoxicológicas **não** são convertidas; unidades desconhecidas são preservadas.",
        "A tabela longa retém unidades e qualificadores de **todos** os parâmetros; a wide publica `val_`/`lim_`/`qual_`/`unid_` dos parâmetros centrais.",
    ], size=12.5, space_after=4)
    add_picture_fit(slide, FIG / "fig_censura.png", 8.75, 1.45, 4.1, 4.1)
    add_box(slide, 8.75, 5.65, 4.1, 1.05, "Por que não imputar LQ/2?",
            ["Imputação cria “medições” inexistentes, distorce médias e IET e mascara a incerteza. A censura fica visível e auditável."],
            fill=PALE_GOLD, title_color=NAVY, body_size=10.5)
    set_notes(slide, 6)


def slide_07(prs):
    slide = new_slide(prs, 7, "Transformações principais: tabela wide, variáveis derivadas e índices", "Transformações",
                      "pipeline_cetesb.py (build_features_coletas_wide, add_conama_screening); Doc/METODOLOGIA_E_VALIDACAO.md; Doc/RESULTADOS_VALIDACAO.md")
    add_bullets(slide, 0.5, 1.2, 7.55, 5.5, [
        "**Pivot longo → wide** por coleta (ponto, data, hora): **39.750 × 568** colunas; medições não numéricas viram indicadores (chuva 24 h, ecotoxicidade, coloração).",
        "**Tempo**: ano, mês, trimestre, `mes_sin`/`mes_cos`, período chuvoso (out–mar), indicadores trimestrais (JFM…), dias desde a coleta anterior.",
        "**Nitrogênio total**: medição direta tem prioridade (4.433); senão **soma Kjeldahl + nitrato + nitrito só com os 3 componentes exatos** (13.519); caso contrário indeterminado (21.798). **Ausência ≠ zero**; diferenças negativas (Kjeldahl − amoniacal, ST − SDT) ficam indeterminadas.",
        "**Oxigênio dissolvido**: saturação teórica (temperatura, altitude), % de saturação e déficit. **Defasagens**, deltas e médias móveis (4 coletas) para 8 parâmetros-chave.",
        "**IET (Lamparelli/CETESB)**: PT e clorofila em µg/L, equações distintas para **lótico** e **lêntico**; média dos componentes disponíveis + `iet_componentes_disponiveis`; sem equação para salobras/ambiente desconhecido.",
        "**IQA**: apenas `iqa_experimental` (as 9 curvas oficiais não estão validadas) — sem classificação oficial e sem uso em modelos.",
        "**CONAMA 357/2005**: triagem **por amostra** de OD, DBO, turbidez, pH, P total (classe × ambiente) e amônia (dependente do pH); nulo = indeterminado; `qtd_parametros_conama_avaliados` acompanha a contagem.",
    ], size=12, space_after=4)
    add_picture_fit(slide, FIG / "fig_nitrogenio.png", 8.3, 1.25, 4.55, 2.4)
    add_text(slide, 8.3, 3.8, 4.55, 0.35, "Regressões corrigidas (exemplo BILL02030)", size=12.5, color=TEAL, bold=True)
    rows = [("Caso", "Antes", "Depois"),
            ("N total, 14/01/2016", "0,41 mg/L", "2,40 mg/L (Medido)"),
            ("IET, 28/01/2010", "67,37 Hipereutr.", "61,97 Eutrófico"),
            ("Prob. THM ausente = risco 0", "1.622 casos", "0 casos"),
            ("Condutividade mS/cm × µS/cm", "escalas mistas", "µS/cm"),
            ("Relações ANA > 15 km", "produzidas", "não publicadas")]
    add_table(slide, 8.3, 4.2, 4.55, rows, [1.95, 1.2, 1.4], size=9.5, row_h=0.36, header_size=10)
    set_notes(slide, 7)


def slide_08(prs):
    slide = new_slide(prs, 8, "Integração ANA, publicação em SQL, mapa e verificação", "Publicação",
                      "integrar_ana_etas.py; publicar_resultados_sql.py; app_mapa_sp.py; Doc/EQUIVALENCIA_PIPELINE.md; Doc/RESULTADOS_VALIDACAO.md")
    add_bullets(slide, 0.5, 1.2, 6.0, 5.5, [
        "**ANA/SNIRH** (ArcGIS REST, TLS validado, paginação conferida): **503 captações** superficiais em SP e **544 relações CETESB–ETA candidatas** por distância (≤ 15 km) + similaridade de nome. `vinculo_confirmado = falso` — hipóteses, não conexões hídricas.",
        "**Azure SQL (dbo)**: 6 tabelas (`features_coletas_wide` 39.750; `features_resumo_parametros` 45.336; `estudo_thm_base`; `predicoes_risco_thm`; `ana_captacoes_etas_sp` 503; `relacao_cetesb_ana_etas` 544) + `predicoes_pfthm_recalibradas` (39.750 × 23).",
        "Carga em **tabela temporária → conferência integral → troca transacional**; versões anteriores preservadas em schema de backup; tabelas brutas (1 por ponto) intactas.",
        "**Equivalência** local × SQL × Parquet: diferença numérica máxima **0** em todas as tabelas; cache do mapa 39.750 × 129 colunas, idêntico pelos dois caminhos.",
        "**Mapa (Flask + Leaflet)**: camada padrão “PFTHM medido ou recalibrado” da **mesma coleta** (5.905 medidos, 8.292 estimados, 25.553 indeterminados); snapshots escolhem **uma coleta real** por período; IPT histórico só como comparação.",
        "**Verificação**: 30 testes unitários (sem portal, ANA ou banco), navegação real com Chromium, `verificar_conclusoes.py` **64/64**.",
    ], size=12, space_after=4)
    pic = add_picture_fit(slide, MAPA, 6.75, 1.25, 6.1, 4.3)
    add_text(slide, 6.75, 5.65, 6.1, 1.0,
             "Mapa interativo: 658 pontos georreferenciados, 503 captações ANA, 39.749 coletas com coordenadas. Estimativas têm contorno tracejado; o painel mostra origem, equação, status e desempenho de teste do modelo.",
             size=10.5, color=GRAY, italic=True)
    set_notes(slide, 8)


def slide_09(prs):
    slide = new_slide(prs, 9, "Equações históricas do IPT (2012): avaliação fora da amostra", "Modelos históricos",
                      "Doc/pipeline/MODELOS_IPT_COD.md; Doc/USO_EQUACOES_1_E_2_IPT.md; avaliar_modelos_ipt.py; Doc/pipeline/avaliacao_modelos_ipt.json")
    rows = [("Ponto de origem", "Equação (PFTHM em µg/L; COD em mg/L; JFM = 1 em jan–mar)", "R² original"),
            ("ANOR02300 — eq. 1", "PFTHM = 235 + 15,9 · COD + 282 · JFM", "81,5 %"),
            ("ARPE02800 — eq. 2", "PFTHM = −1983 + 669 · COD − 43,3 · COD²", "62,0 %")]
    add_table(slide, 0.5, 1.2, 12.3, rows, [2.6, 7.9, 1.8], size=12, row_h=0.36)
    add_text(slide, 0.5, 2.4, 5.4, 0.38, "Teste com pares exatos COD–PFTHM da mesma coleta, a partir de 2013", size=12.5, color=TEAL, bold=True)
    add_bullets(slide, 0.5, 2.8, 5.4, 3.95, [
        "Ambas calculadas em **todos** os pontos com COD exato (13.889 coletas, 502 pontos); fora do ponto de origem = **extrapolação experimental**, rotulada como tal.",
        "**No ponto original**: eq. 1 R² = **−0,169** (n = 16); eq. 2 R² = **−0,835** (n = 54; 9 previsões negativas). R² < 0 ⇒ pior que prever a média.",
        "**Transferidas**: eq. 1 R² = **0,039** (n = 4.753, 112 pontos); eq. 2 colapsa: **2.647 negativas**, RMSE > 21.000 µg/L.",
        "Negativos são rejeitados (não zerados) e preservados em colunas `_bruto`. Seleção operacional histórica: eq. 2 em ARPE02800, eq. 1 nos demais; **PFTHM medido sempre tem prioridade**.",
        "Modelos logísticos de risco do IPT **desativados**: faltam UV254 medido, IQA compatível e pares água bruta/tratada. **1.622** casos de “probabilidade ausente = risco zero” eliminados.",
    ], size=11.5, space_after=4)
    add_picture_fit(slide, FIG / "fig_scatter_ipt.png", 6.1, 2.35, 6.75, 4.4)
    set_notes(slide, 9)


def slide_10(prs):
    slide = new_slide(prs, 10, "Treinamento I: dados e protocolo de partição (fixado antes do ajuste)", "Treinamento",
                      "recalibrar_pfthm.py (point_group, split_masks); Doc/pipeline/RECALIBRACAO_PFTHM.md; Doc/RECALIBRACAO_EQUACAO2_IPT.md")
    add_bullets(slide, 0.5, 1.18, 12.3, 1.15, [
        "**Alvo**: exclusivamente `pfthm_observado_ug_l` exato (nunca `pfthm_final` nem previsões). **Preditor**: COD exato (mg/L). **5.597 pares** da mesma coleta em **113 pontos**; nenhum outlier removido.",
        "**Partição por ponto**: grupo = SHA-256(“pfthm-recal-v1:” + código) mod 5 → **0** teste espacial · **1** validação espacial · **2–4** desenvolvimento. Não usa COD nem PFTHM. **Cortes temporais**: treino ≤ 2020 · validação 2021–2022 · teste ≥ 2023.",
    ], size=12, space_after=3)
    # matriz grupos × períodos
    x0, y0, lw, cw, rh = 0.5, 2.45, 1.75, 1.72, 0.98
    for i, label in enumerate(["≤ 2020", "2021–2022", "≥ 2023"]):
        add_box(slide, x0 + lw + i * cw, y0, cw - 0.06, 0.42, label, fill=NAVY, title_color=WHITE, title_size=11.5, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    row_labels = ["Grupos 2–4\n(desenvolvimento)", "Grupo 1\n(validação espacial)", "Grupo 0\n(teste espacial)"]
    for j, label in enumerate(row_labels):
        add_box(slide, x0, y0 + 0.48 + j * rh, lw - 0.06, rh - 0.06, label, fill=LIGHT, title_color=NAVY, title_size=10.5, anchor=MSO_ANCHOR.MIDDLE)
    cell = lambda col, row, span_c, span_r, title, body, fill, color: add_box(
        slide, x0 + lw + col * cw, y0 + 0.48 + row * rh, cw * span_c - 0.06, rh * span_r - 0.06, title, body,
        fill=fill, title_color=color, title_size=11, body_size=9.5, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cell(0, 0, 1, 1, "Treino inicial", ["2.214 coletas · 64 pontos"], PALE_NAVY, NAVY)
    cell(1, 0, 1, 1, "Validação temporal", ["451 coletas · 61 pontos"], PALE_GOLD, NAVY)
    cell(0, 1, 2, 1, "Validação espacial", ["657 coletas · 17 pontos (≤ 2022)"], PALE_GOLD, NAVY)
    cell(2, 0, 1, 2, "TESTE TEMPORAL", ["1.105 coletas · 81 pontos", "2023–2026, grupos 1–4", "nunca em ajuste/seleção"], PALE_ORANGE, ORANGE)
    cell(0, 2, 3, 1, "TESTE ESPACIAL", ["1.170 coletas · 24 pontos inteiros, todos os anos · nunca em ajuste/seleção"], PALE_ORANGE, ORANGE)
    add_rect(slide, x0 + lw - 0.03, y0 + 0.45, 2 * cw, 2 * rh - 0.03, None, line=TEAL, dash=MSO_LINE_DASH_STYLE.DASH, line_width=2.25)
    add_text(slide, x0 + lw, y0 + 0.48 + 3 * rh + 0.02, 3 * cw, 0.3,
             "Tracejado: **ajuste final** = treino + validações (3.322 coletas · 82 pontos · ≤ 2022), após a seleção congelada.",
             size=10, color=TEAL)
    rows = [("Etapa", "Coletas", "Pontos", "Papel"),
            ("Treino inicial", "2.214", "64", "ajusta os candidatos"),
            ("Validação temporal", "451", "61", "seleção de estrutura"),
            ("Validação espacial", "657", "17", "seleção de estrutura"),
            ("Ajuste final", "3.322", "82", "coeficientes publicados"),
            ("Teste temporal", "1.105", "81", "só avalia"),
            ("Teste espacial", "1.170", "24", "só avalia")]
    add_table(slide, 7.55, 2.45, 5.3, rows, [1.75, 0.95, 0.85, 1.75], size=10.5, row_h=0.36, highlight_rows=(4,))
    add_box(slide, 7.55, 5.15, 5.3, 1.5, "Controles contra vazamento",
            ["Testes disjuntos entre si e excluídos de ajuste e seleção; sem reajuste com a totalidade dos dados.",
             "Teste automatizado: perturbar os alvos dos conjuntos de teste **não altera** coeficientes nem a seleção (`RecalibrationTests`)."],
            fill=PALE_TEAL, title_color=TEAL, body_size=10.5)
    set_notes(slide, 10)


def slide_11(prs):
    slide = new_slide(prs, 11, "Treinamento II: estruturas candidatas, ajuste por OLS e seleção", "Treinamento",
                      "recalibrar_pfthm.py (design, fit_model, calibrate); Doc/RECALIBRACAO_EQUACAO2_IPT.md; Doc/pipeline/RECALIBRACAO_PFTHM.md")
    add_bullets(slide, 0.5, 1.2, 6.15, 5.5, [
        "**Candidatos** (formas funcionais das equações do IPT, coeficientes reestimados):",
        (1, "**Linear + sazonalidade**: PFTHM = a + b·COD + c·JFM"),
        (1, "**Quadrático**: PFTHM = a + b·COD + c·COD²"),
        (1, "**Misto**: linear + JFM + intercepto por ponto com penalização ridge λ ∈ {1, 10, 100, 1.000}; coeficientes globais não penalizados; ponto novo recebe efeito 0"),
        "**Ajuste**: mínimos quadrados ordinários (`np.linalg.lstsq`, SVD) sobre **z = (COD − média)/desvio** do conjunto de ajuste, por condicionamento numérico; coeficientes reconvertidos **algebricamente** para COD em mg/L (mesma curva).",
        "**Referências não concorrentes**: média do treino e as duas equações históricas do IPT.",
        "**Critério de seleção**: média aritmética dos RMSE brutos das validações temporal e espacial → **quadrático 164,29** < misto λ=10 166,29 < linear 173,92 µg/L.",
        "**Reajuste final** do quadrático em treino + validações (3.322 coletas, 82 pontos, ≤ 2022). Faixa de COD do ajuste: **1–159 mg/L** = domínio de aceitação da previsão.",
    ], size=12.5, space_after=5)
    add_picture_fit(slide, FIG / "fig_validacao.png", 6.85, 1.2, 6.0, 2.95)
    add_box(slide, 6.85, 4.3, 6.0, 1.25, "Modelo selecionado (coeficientes congelados em `modelo_pfthm_mapa.py`)",
            ["**PFTHM = 152,945813 + 45,810177 · COD − 0,280725389 · COD²**",
             "Eq. 2 original: −1983 + 669·COD − 43,3·COD². Termo quadrático ≈ 150× menor em módulo ⇒ sem queda para valores negativos em COD moderado."],
            fill=PALE_TEAL, title_color=TEAL, title_size=11.5, body_size=11)
    add_box(slide, 6.85, 5.65, 6.0, 1.05, "Também reestimados (para comparação)",
            ["Linear: 240,13 + 15,06·COD + 109,38·JFM  ·  Misto (λ = 10): 250,89 + 12,16·COD + 111,14·JFM + efeito do ponto"],
            fill=LIGHT, title_color=NAVY, title_size=11, body_size=10.5)
    set_notes(slide, 11)


def slide_12(prs):
    slide = new_slide(prs, 12, "Resultados nos conjuntos de teste reservados", "Treinamento → Resultados",
                      "resultados_recalibracao/pfthm_recal_20261119T221745Z/modelos_e_avaliacao.json; Doc/pipeline/RECALIBRACAO_PFTHM.md; Doc/RESUMO_ARTIGO.md (3.5–3.6)")
    add_picture_fit(slide, FIG / "fig_testes.png", 0.5, 1.15, 12.3, 3.6)
    rows = [("Teste reservado (n)", "Modelo", "MAE (µg/L)", "RMSE (µg/L)", "R²", "Viés (µg/L)"),
            ("Temporal 2023–2026 (1.105)", "IPT eq. 1 (histórica)", "153,75", "218,85", "0,036", "+17,84"),
            ("Temporal 2023–2026 (1.105)", "Quadrático recalibrado", "120,69", "188,09", "0,288", "−22,03"),
            ("Espacial, 24 pontos (1.170)", "IPT eq. 1 (histórica)", "161,69", "235,86", "0,053", "+14,85"),
            ("Espacial, 24 pontos (1.170)", "Quadrático recalibrado", "131,84", "204,25", "0,290", "−23,21")]
    add_table(slide, 0.5, 4.88, 8.05, rows, [2.2, 1.95, 1.0, 1.05, 0.8, 1.05], size=10.5, row_h=0.3, header_size=10, highlight_rows=(2, 4))
    add_text(slide, 0.5, 6.42, 8.05, 0.34,
             "Média do ajuste como referência: RMSE 225,01 / 244,43 e R² −0,019 / −0,017. IPT eq. 2: RMSE 675,31 / 31.767,87 (R² −8,18 / −17.185). Métricas brutas, sem filtrar negativos; 1 observação do teste espacial excede a faixa de COD (sem ela, RMSE 204,22).",
             size=9, color=GRAY)
    add_box(slide, 8.75, 4.88, 4.1, 1.88, "Leitura dos resultados",
            ["Ganho consistente sobre as equações históricas nos dois eixos, mas o modelo explica **≈ 29 %** da variância e subestima ≈ 22 µg/L.",
             "RMSE (188–204) ≈ distância entre a mediana observada (294) e o limiar de 400 µg/L ⇒ **triagem**, não classificação de coletas.",
             "Publicado em `dbo.predicoes_pfthm_recalibradas` (39.750 × 23): **13.888 previsões utilizáveis em 502 pontos**; `status_predicao` por linha."],
            fill=PALE_ORANGE, title_color=ORANGE, title_size=11.5, body_size=9.5)
    set_notes(slide, 12)


def slide_13(prs):
    slide = new_slide(prs, 13, "O que os dados mostram: distribuição do PFTHM observado (2010–2026)", "Resultados",
                      "resultados_v2/estudo_thm_base.parquet (PFTHM exato); predicoes_pfthm_recalibradas.parquet; Doc/RESUMO_ARTIGO.md (seção 4.1); verificar_conclusoes.py")
    add_picture_fit(slide, FIG / "fig_pfthm_dist.png", 0.5, 1.15, 12.3, 4.25)
    add_bullets(slide, 0.5, 5.45, 6.1, 1.35, [
        "**5.905** medições exatas em **120** pontos: mediana **294**; P75 **428**; P90 588; P95 703; P99 1.060; máximo 2.650 µg/L.",
        "**95,9 %** > 100 · **33,4 %** > 373 (THM 80 pela reta histórica) · **28,8 %** > 400 (proxy IPT) · **20,9 %** > 461 (THM 100).",
    ], size=11.5, space_after=3)
    add_bullets(slide, 6.75, 5.45, 6.1, 1.35, [
        "**14 de 98** pontos com n ≥ 20 têm mediana > 400: RGDE02030 (637), AVEC02800 (570), PCAB02220 (548), TIET02090 (505), SORO02300 (479)… com 58–81 % das amostras acima de 400.",
        "Mediana anual **215–253** (2010–2014) → **308–383** (2018–2026, exceto 2024 = 280): tendência **não testada** formalmente (hipótese). Previsões recalibradas (13.888): mediana 332; 24,7 % > 400.",
    ], size=11.5, space_after=3)
    set_notes(slide, 13)


def slide_14(prs):
    slide = new_slide(prs, 14, "Conclusões, limitações e próximos passos", "Conclusões",
                      "Doc/RESUMO_ARTIGO.md (seções 4.2–4.4); Doc/TUTORIAL_REPRODUCAO.md (seções 4–7)")
    add_box(slide, 0.5, 1.2, 4.0, 0.5, "SUSTENTADO PELOS DADOS", fill=TEAL, title_color=WHITE, title_size=12, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_box(slide, 0.5, 1.78, 4.0, 4.1, "", [
        "**1. Pressão elevada e disseminada de precursores de THM na água bruta.** ≈ 29 % das amostras acima de 400 µg/L; em 14 mananciais essa condição é a mediana; medianas anuais mais altas desde 2015. Fator de risco a montante da desinfecção.",
        "",
        "**2. COD isolado é preditor insuficiente de PFTHM.** Equações históricas não generalizam (R² ≤ 0,05 fora do ajuste; negativo nos pontos de origem). O quadrático recalibrado reduz o erro, mas explica ≈ 29 % da variância. A saturação em COD alto sugere que a **composição** da matéria orgânica (SUVA/UV254, origem algal, brometo) pesa mais que a quantidade.",
        "",
        "Uso adequado do modelo: **triagem e priorização de monitoramento**, não classificação de coletas individuais nem decisão regulatória.",
    ], fill=PALE_TEAL, body_size=11.5)
    add_box(slide, 4.67, 1.2, 4.0, 0.5, "NÃO SUSTENTADO PELOS DADOS", fill=ORANGE, title_color=WHITE, title_size=12, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_box(slide, 4.67, 1.78, 4.0, 4.1, "", [
        "**Risco à saúde do consumidor.** Três razões:",
        "• PFTHM é ensaio de **potencial** (limite superior de precursores), não THM na água distribuída.",
        "• **Não há medição de THM** na saída de ETA ou na rede: `thm_eta_observado_ug_l` é nulo em 100 % das linhas.",
        "• A conversão THM = (PFTHM − 21,334)/4,4 é uma reta de **2012, de um único sistema**, não recalibrada; o vínculo manancial–ETA (ANA, ≤ 15 km) **não foi confirmado**.",
        "",
        "Formulação defensável: os mananciais apresentam potencial frequentemente compatível com excedência de 100 µg/L de THM **caso o tratamento não remova precursores adequadamente**. Não se conclui que a água distribuída exceda o padrão.",
    ], fill=PALE_ORANGE, body_size=11.5)
    add_box(slide, 8.84, 1.2, 4.0, 0.5, "PRÓXIMOS PASSOS", fill=NAVY, title_color=WHITE, title_size=12, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_box(slide, 8.84, 1.78, 4.0, 4.1, "", [
        "1. Séries de **THM em água tratada** (SISAGUA/MS, concessionárias) pareadas no tempo com o PFTHM do manancial.",
        "2. **Vínculo manancial–ETA** por cadastro de outorga e dados operacionais, em vez de distância.",
        "3. Preditores adicionais: **UV254/SUVA, brometo, pH, temperatura, dose de cloro** — modelar THM efetivo, não potencial.",
        "4. **Teste formal de tendência** (Mann-Kendall sazonal por ponto) e sazonalidade ligada a florações algais.",
        "5. IQA oficial (9 curvas) validado contra exemplos da CETESB antes de publicar.",
    ], fill=PALE_NAVY, body_size=11.5)
    add_box(slide, 0.5, 6.0, 12.34, 0.72,
            "Reprodução completa (sem banco):  `python reprocessar_local.py` → `python avaliar_modelos_ipt.py` → `python recalibrar_pfthm.py` → `python verificar_conclusoes.py` (esperado: 64/64 verificações conferem)",
            fill=LIGHT, title_color=NAVY, title_size=10.5, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
    set_notes(slide, 14)


# ----------------------------------------------------------------------------- roteiro
def write_roteiro():
    lines = [
        "# Roteiro de apresentação — leitura e estudo por slide",
        "",
        "Apresentação: `Apresentacao_CETESB_PFTHM.pptx` (14 slides, 16:9). Este roteiro acompanha cada slide com a **fala sugerida**, "
        "os **pontos para estudar** (com os arquivos onde cada afirmação pode ser conferida) e **perguntas prováveis** com respostas curtas. "
        "O mesmo texto está nas notas do orador de cada slide.",
        "",
        "Tempo total sugerido: ≈ 25 minutos de fala + perguntas. Todos os números citados são reproduzíveis com "
        "`python verificar_conclusoes.py` (64/64) a partir dos artefatos locais; versões: base `2026-11-17-v4-ipt-cod`, "
        "recalibração `pfthm_recal_20261119T221745Z`.",
        "",
        "## Sumário",
        "",
    ]
    for i, item in enumerate(ROTEIRO, 1):
        lines.append(f"{i}. [{item['titulo']}](#slide-{i}) — {item['tempo']}")
    lines.append("")
    lines.append("## Dicas gerais de apresentação")
    lines.append("")
    lines += [
        "- Repita o limite de interpretação sempre que falar de risco: **PFTHM é potencial no manancial, não THM na torneira**.",
        "- Diferencie com clareza os três papéis das equações do IPT: aplicação direta (histórico), forma funcional recalibrada e baseline nos testes.",
        "- Quando citar métricas, diga sempre de qual conjunto vêm (validação × teste reservado) e que são **brutas** (incluem negativos).",
        "- Se faltar tempo, os slides 5 e 8 podem ser resumidos em uma frase cada; os slides 10–12 e 14 são o núcleo.",
        "",
    ]
    for i, item in enumerate(ROTEIRO, 1):
        lines += [f'<a id="slide-{i}"></a>', "", f"## Slide {i} — {item['titulo']}", "", f"**Tempo sugerido:** {item['tempo']}", "",
                  "### O que está no slide", "", item["conteudo"], "", "### Fala sugerida", ""]
        for paragraph in item["fala"]:
            lines += [paragraph, ""]
        lines += ["### Para estudar e dominar", ""]
        lines += [f"- {b}" for b in item["estudo"]]
        lines.append("")
        if item.get("perguntas"):
            lines += ["### Perguntas prováveis", ""]
            for q, a in item["perguntas"]:
                lines += [f"- **{q}**  ", f"  {a}"]
            lines.append("")
        if item.get("transicao"):
            lines += [f"**Transição:** {item['transicao']}", ""]
    MD.write_text("\n".join(lines), encoding="utf-8")


def main():
    if len(ROTEIRO) != TOTAL:
        raise ValueError(f"Roteiro com {len(ROTEIRO)} itens; esperado {TOTAL}.")
    for name in ["fig_cobertura", "fig_censura", "fig_nitrogenio", "fig_scatter_ipt", "fig_validacao", "fig_testes", "fig_pfthm_dist"]:
        if not (FIG / f"{name}.png").exists():
            raise FileNotFoundError(f"Figura ausente: {name}.png — execute gerar_figuras.py")
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    for build in [slide_01, slide_02, slide_03, slide_04, slide_05, slide_06, slide_07,
                  slide_08, slide_09, slide_10, slide_11, slide_12, slide_13, slide_14]:
        build(prs)
    prs.save(PPTX)
    write_roteiro()
    print(f"PPTX: {PPTX} ({len(prs.slides)} slides)")
    print(f"Roteiro: {MD}")


if __name__ == "__main__":
    main()
