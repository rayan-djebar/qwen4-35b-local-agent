"""Donne les outils de outils.py a n'importe quel agent MCP (Qwen Code, OpenCode...). Dossier de travail = dossier courant.

  python serveur_mcp.py          sert les outils (stdio), lance par l'agent
  python serveur_mcp.py --test   auto-controle
"""
import contextlib, os, sys

from mcp.server import MCPServer
from mcp.types import ImageContent, TextContent

import outils

DOSSIER = os.path.realpath(os.getcwd())
serveur = MCPServer("outils")


def chemin(relatif):
    c = os.path.realpath(os.path.join(DOSSIER, relatif))
    if c != DOSSIER and not c.startswith(DOSSIER + os.sep):
        raise ValueError("path outside the workspace")
    return c


def rendre(f, *a) -> list[TextContent | ImageContent]:
    """Resultat de outils.py (texte, ou texte + images) -> contenu MCP. Leurs messages partent sur stderr : stdout est reserve au protocole."""
    with contextlib.redirect_stdout(sys.stderr):
        r = f(*a)
    texte, images = r if isinstance(r, tuple) else (r, [])
    blocs: list[TextContent | ImageContent] = [TextContent(type="text", text=texte or "no result")]
    for i in images:
        nom, uri = i if isinstance(i, tuple) else ("", i)
        blocs += [TextContent(type="text", text=nom)] if nom else []
        blocs.append(ImageContent(type="image", data=uri.split(",", 1)[1], mime_type="image/jpeg"))
    return blocs


@serveur.tool()
def web_search(query: str) -> list[TextContent | ImageContent]:
    """Search the web (a few keywords work best). Returns titles, links and snippets."""
    return rendre(outils.chercher, query)


@serveur.tool()
def web_page(url: str) -> list[TextContent | ImageContent]:
    """Read a web page as text with a real invisible browser. Use it when web_fetch fails or the page needs JavaScript."""
    return rendre(outils.page_navigateur, url)


@serveur.tool()
def video(url: str, start: str = "", end: str = "") -> list[TextContent | ImageContent]:
    """Watch a public video or post (YouTube, TikTok, Instagram, X/Twitter and most video sites): description, timed transcript, and images of what is
    on screen. Given a channel or profile, lists its latest posts. start and end (such as 1:30) look closer at a part."""
    return rendre(outils.video, url, DOSSIER, start, end)


@serveur.tool()
def look(source: str, pages: str = "") -> list[TextContent | ImageContent]:
    """Look at an image, at the pages of a PDF (pages: for example 9-16, 8 at most), or at an HTML page of the workspace as displayed on a phone and on a
    computer, with its JavaScript errors. source: workspace path, or http(s) link of an image."""
    return rendre(outils.regarder, source, DOSSIER, chemin, pages)


@serveur.tool()
def make_pdf(source: str, output: str) -> list[TextContent | ImageContent]:
    """Turn a Markdown or HTML file of the workspace into a professional A4 PDF, and see its pages. Read the skill documents-pdf first."""
    return rendre(outils.faire_pdf, source, output, DOSSIER, chemin)


@serveur.tool()
def make_image(prompt: str, output: str, size: str = "", source: str = "", count: str = "") -> list[TextContent | ImageContent]:
    """Draw a picture with the image generator of this computer, or modify an existing one (source), and see the result. Read the skill images-generees
    first. prompt: complete description in English. output: path of the .png. size: square, landscape, portrait, wide or tall. count: 1 to 4 variants."""
    def dessin():
        f = outils.dessiner(prompt, output, chemin, size, source, count)
        return "saved: " + ", ".join(os.path.relpath(x, DOSSIER) for x in f), [outils.image_uri(x, 1024) for x in f]
    return rendre(dessin)


if __name__ == "__main__":
    if "--test" in sys.argv:
        b = rendre(lambda: ("t", [("vue", "data:image/jpeg;base64,QQ=="), "data:image/jpeg;base64,Qg=="]))
        assert [x.type for x in b] == ["text", "text", "image", "image"] and getattr(b[3], "data") == "Qg=="
        assert rendre(lambda: "")[0].text == "no result"
        for mauvais in ("..", "../x", "C:/Windows"):
            try:
                chemin(mauvais)
            except ValueError:
                continue
            raise AssertionError(mauvais)
        print("auto-controle OK")
    else:
        serveur.run()
