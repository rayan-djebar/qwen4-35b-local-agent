# Lance dans le bac a sable par outils.faire_pdf, avec SOURCE, SORTIE, PAGES (du sommaire) et SERRE (0 a 3 : place gagnee) deja definis. Markdown -> HTML mis en page.
import html, json, re
import markdown
from latex2mathml.converter import convert
from pygments.formatters import HtmlFormatter

texte = open(SOURCE, encoding="utf-8-sig").read().replace("\r\n", "\n")
meta = {}
if m := re.match(r"---\n(.*?)\n---\n", texte, re.S):
    for ligne in m[1].splitlines():
        cle, _, valeur = ligne.partition(":")
        meta[cle.strip().lower()] = valeur.strip().strip("\"'")
    texte = texte[m.end():]
if m := re.match(r"\s*# (.+)\n", texte):  # un titre de niveau 1 en tete du texte sert de titre au document
    meta.setdefault("title", m[1].strip())
    texte = texte[m.end():]
oui = lambda cle: meta.get(cle, "").lower() in ("true", "yes", "oui", "1")

francais = meta.get("lang", "fr").startswith("fr")
insecables = lambda t: re.sub(r"(?<=\S) (?=[%€;?!»]|:(?![-:]))|(?<=«) ", "\u00a0", t) if francais else t

formules = []
def formule(m):
    f = convert((m[1] or m[2]).strip(), display="block" if m[1] else "inline")
    formules.append(re.sub(r"((?<!<msub>)(?<!<msup>)<m[io]>(?:log|ln|exp|sin|cos|tan|max|min|det|dim)</m[io]>|<msu[bp]><m[io]>(?:log|sin|cos|tan)</m[io]>(?:<mrow>)?<mn>\d+</mn>(?:</mrow>)?</msu[bp]>)(?=<m[in]|<msu|<mfrac)", r'\1<mspace width="0.17em"/>', f))
    return f"zzformule{len(formules) - 1}zz"
schemas = []
def schema(m):
    schemas.append(f'<figure class="schema"><pre class="mermaid">{html.escape(m[2])}</pre>' + (f"<figcaption>{html.escape(insecables(m[1].strip()), quote=False)}</figcaption>" if m[1].strip() else "") + "</figure>")
    return f"zzschema{len(schemas) - 1}zz"
texte = re.sub(r"^```mermaid[ \t]*([^\n]*)\n(.*?)^```[ \t]*$", schema, texte, flags=re.S | re.M)
morceaux = re.split(r"(^```.*?^```|`[^`\n]+`)", texte, flags=re.S | re.M)  # rien n'est touche dans le code
texte = "".join(x if i % 2 else insecables(re.sub(r"\$\$(.+?)\$\$|\$(?![\s\d.,]*\s)([^$\n]+?)(?<!\s)\$(?!\w)", formule, x, flags=re.S)) for i, x in enumerate(morceaux))

md = markdown.Markdown(extensions=["tables", "fenced_code", "codehilite", "toc", "footnotes", "attr_list", "admonition", "sane_lists", "md_in_html", "def_list", "smarty"],
                       extension_configs={"codehilite": {"guess_lang": False}, "smarty": {"smart_dashes": False, "smart_ellipses": False,
                                          "substitutions": {"left-double-quote": "«&nbsp;", "right-double-quote": "&nbsp;»"} if francais else {}}})
corps = md.convert(texte)
corps = re.sub(r"zzformule(\d+)zz", lambda m: formules[int(m[1])], corps)
corps = re.sub(r"<p>zzschema(\d+)zz</p>", lambda m: schemas[int(m[1])], corps)
corps = re.sub(r"<p>(<math[^>]*display=\"block\".*?</math>)</p>", r"\1", corps, flags=re.S)
corps = re.sub(r'<p>(<img [^>]*?alt="([^"]*)"[^>]*>)</p>', lambda m: f"<figure>{m[1]}" + (f"<figcaption>{m[2]}</figcaption>" if m[2] else "") + "</figure>", corps)

e = lambda cle: html.escape(insecables(meta.get(cle, "")).replace("'", "’") if francais else meta.get(cle, ""), quote=False)
texte_sans_code = "".join(x for i, x in enumerate(morceaux) if not i % 2)
remarques = [f"note [^{n}] is defined but nothing refers to it: put [^{n}] in the text or delete it"
             for n in re.findall(r"^\[\^([^\]]+)\]:", texte_sans_code, re.M) if not re.search(rf"\[\^{re.escape(n)}\](?!:)", texte_sans_code)]
infos = " · ".join(x for x in (e("author"), e("date")) if x)
if oui("cover"):
    tete = f'<header class="garde"><div class="bande"></div><h1>{e("title")}</h1><div class="sous">{e("subtitle")}</div><div class="infos">{infos}</div></header>'
elif meta.get("title"):
    tete = f'<header class="titre"><h1>{e("title")}</h1>' + (f'<p class="sous">{e("subtitle")}</p>' if meta.get("subtitle") else "") + (f'<p class="infos">{infos}</p>' if infos else "") + "</header>"
else:
    tete = ""

sommaire, titres = "", [html.unescape(re.sub("<.*?>", "", t)) for t in re.findall(r"<h[1-6][^>]*>(.*?)</h[1-6]>", corps, re.S)]
if oui("toc"):
    lignes, reste = [], list(PAGES)
    def ajouter(titres, niveau):
        for t in titres:
            page = ""
            nom = re.sub(r"\W+", "", html.unescape(t["name"])).lower()
            for i, (titre, p) in enumerate(reste):
                if re.sub(r"\W+", "", titre).lower() == nom:
                    page = p
                    del reste[:i + 1]
                    break
            lignes.append(f'<a class="n{niveau}" href="#{t["id"]}"><span>{t["name"]}</span><i></i><b>{page}</b></a>')
            if niveau < 2:
                ajouter(t["children"], niveau + 1)
    ajouter(md.toc_tokens, 1)
    titre = "Contents" if meta.get("lang", "fr").startswith("en") else "Sommaire"
    sommaire = f'<nav class="sommaire{"" if len(lignes) > 14 else " court"}"><h2>{titre}</h2>{"".join(lignes)}</nav>'

MERMAID = """<script src="/_theme/mermaid.js"></script><script>(async () => {
const c = getComputedStyle(document.documentElement), v = n => c.getPropertyValue(n).trim();
mermaid.initialize({startOnLoad: false, securityLevel: 'strict', theme: 'base', flowchart: {nodeSpacing: 28, rankSpacing: 30, padding: 9}, state: {nodeSpacing: 28, rankSpacing: 30}, fontFamily: 'Segoe UI, sans-serif', themeVariables: {fontFamily: 'Segoe UI, sans-serif', fontSize: '15px',
  primaryColor: '#eef3f6', primaryBorderColor: v('--accent'), primaryTextColor: v('--encre'), lineColor: v('--gris'), secondaryColor: '#f6f4ee', tertiaryColor: '#f8fafb', clusterBkg: '#f8fafb', clusterBorder: v('--trait'), edgeLabelBackground: '#ffffff'}});
for (const n of document.querySelectorAll('.mermaid')) try { await mermaid.run({nodes: [n]}) } catch (e) { n.textContent = 'MERMAID ERROR: ' + (e.message || e) }
})()</script>"""
css = lambda t: t.replace("\\", "").replace('"', "'").replace("<", "").replace("\n", " ")
style = 'font: 8.4pt "Segoe UI", sans-serif; color: #5b656e;'
pied = f'@page {{ @bottom-left {{ content: "{css(meta.get("footer", meta.get("title", "")))}"; {style} }} @bottom-right {{ content: counter(page) " / " counter(pages); {style} }} }}'
if oui("cover"):
    pied += "@page :first { @bottom-left { content: none } @bottom-right { content: none } }"
if oui("compact"):  # fiches : plus de contenu par page, sans descendre sous 9 points
    pied += "@page { margin: 14mm 15mm 15mm } html { font-size: 9.2pt; line-height: 1.42 } h1 { font-size: 19pt } h2 { font-size: 12.5pt; margin: 1.1em 0 .4em } h3 { font-size: 10.4pt; margin: .9em 0 .3em }"
    pied += "p, ul, ol { margin-bottom: .5em } pre { font-size: 8pt; line-height: 1.38; padding: 2.5mm 3.5mm; margin: .6em 0 .9em } table { font-size: 8.8pt; margin: .5em 0 .9em } td, th { padding: .32em .6em }"
    pied += ".titre { padding-bottom: 3mm; margin-bottom: 4mm } .admonition { padding: 2.5mm 4mm; margin: .7em 0 .9em } figure { margin: .6em 0 .8em } figure img { max-height: 70mm } .colonnes { gap: 7mm }"
    pied += ".schema svg { max-height: 80mm }"
if SERRE:  # le nombre de pages demande est depasse : images plus petites, puis blancs, puis marges et texte (jamais sous 9 points)
    pied += f"figure img {{ max-height: {(0, 58, 48, 38)[SERRE]}mm }} figure img.bandeau {{ height: {(0, 36, 30, 26)[SERRE]}mm }} .schema svg {{ max-height: {(0, 74, 68, 62)[SERRE]}mm }} figure {{ margin: .4em 0 .6em }}"
if SERRE > 1:
    pied += "html { line-height: 1.34 } h2 { margin: .8em 0 .3em } p, ul, ol { margin-bottom: .35em } li { margin: .1em 0 } .admonition { padding: 1.8mm 3.5mm; margin: .5em 0 .6em } td, th { padding: .22em .6em }"
if SERRE > 2:
    pied += "@page { margin: 11mm 13mm 13mm } html { font-size: 9pt } pre { font-size: 7.6pt; line-height: 1.3 }"
if re.fullmatch(r"#[0-9a-fA-F]{6}", meta.get("accent", "")):
    pied += f':root {{ --accent: {meta["accent"]} }}'
open(SORTIE, "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang="{e("lang") or "fr"}"><head><meta charset="utf-8"><title>{e("title")}</title>
<link rel="stylesheet" href="/_theme/theme.css"><style>{HtmlFormatter(style="friendly").get_style_defs(".codehilite")} .codehilite, .codehilite pre {{ background: var(--fond) }} {pied}</style></head>
<body>{tete}{sommaire}<main class="contenu">{corps}</main>{MERMAID if schemas else ""}</body></html>""")
print(json.dumps([bool(sommaire), [html.unescape(e("title")), "Sommaire", "Contents", *titres], remarques, int(meta.get("pages") or 0) if meta.get("pages", "0").isdigit() else 0]))
