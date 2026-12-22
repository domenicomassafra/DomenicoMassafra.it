"""Exercise the exact directory configured for the Pages artifact over HTTP."""

import functools
from http.server import ThreadingHTTPServer
import re
import threading
from urllib.error import HTTPError
from urllib.request import urlopen
import unittest

from pages_support import (
    ROOT,
    QuietHandler,
    artifact_directory,
    contrast_ratio,
    parse,
    root_tokens,
)

INSTAGRAM_PROFILE = "https://www.instagram.com/domenicomassafra.ai/"
UMAMI_SCRIPT = "https://analytics.domenicomassafra.it/script.js"
UMAMI_WEBSITE_ID = "c7ea271d-720e-435f-8a4d-bee6981f20a2"
INSTAGRAM_MESSAGE = "https://ig.me/m/domenicomassafra.ai"
PROMISE = "Ti racconto l'AI a modo mio e la provo davanti a te."
# Owner brand canon (04-areas/divulgazione/brand/design.md). Any other value is off-palette.
CANON_TOKENS = {"--rosso": "#e4002b", "--nero": "#0c0a0b", "--bianco": "#ffffff"}
PUBLIC_FILES = {
    ".nojekyll",
    "index.html",
    "styles.css",
    "img/apertura.jpg",
    "img/barba.jpg",
    "img/disperato.jpg",
    "img/reel-ai-ai-ai.jpg",
    "img/reel-chi-sono.jpg",
    "img/reel-snake.jpg",
    "favicon.svg",
    "share.png",
    "fonts/archivo.woff2",
    "fonts/OFL.txt",
    "robots.txt",
    "sitemap.xml",
    "privacy/index.html",
    "terms/index.html",
    "dstack-drive/index.html",
    "dstack-drive/privacy/index.html",
    "hark-icons/capo.png",
    "hark-icons/signor-coding.png",
    "hark-icons/signor-dipendente.png",
    "hark-icons/signor-divulgazione.png",
    "hark-icons/signor-fitness.png",
    "hark-icons/signor-marketing.png",
    "hark-icons/signor-media.png",
    "hark-icons/signor-psicologo.png",
    "hark-icons/signor-rivendita.png",
    "hark-icons/signor-studio.png",
    "hark-icons/app-aiconic-agency.png",
    "hark-icons/app-dichiarazioni-pubbliche.png",
    "hark-icons/app-domenico-massafra.png",
    "hark-icons/app-plancia.png",
    "hark-icons/app-strumentini.png",
    "hark-icons/capo-avatar.png",
    "hark-icons/signor-coding-avatar.png",
    "hark-icons/signor-dipendente-avatar.png",
    "hark-icons/signor-divulgazione-avatar.png",
    "hark-icons/signor-fitness-avatar.png",
    "hark-icons/signor-marketing-avatar.png",
    "hark-icons/signor-media-avatar.png",
    "hark-icons/signor-psicologo-avatar.png",
    "hark-icons/signor-rivendita-avatar.png",
    "hark-icons/signor-studio-avatar.png",
}
HARK_ICON_DIMENSIONS = {
    "hark-icons/app-aiconic-agency.png": (512, 512),
    "hark-icons/app-dichiarazioni-pubbliche.png": (512, 512),
    "hark-icons/app-domenico-massafra.png": (512, 512),
    "hark-icons/app-plancia.png": (512, 512),
    "hark-icons/app-strumentini.png": (512, 512),
    "hark-icons/capo-avatar.png": (320, 320),
    "hark-icons/signor-coding-avatar.png": (320, 320),
    "hark-icons/signor-dipendente-avatar.png": (320, 320),
    "hark-icons/signor-divulgazione-avatar.png": (320, 320),
    "hark-icons/signor-fitness-avatar.png": (320, 320),
    "hark-icons/signor-marketing-avatar.png": (320, 320),
    "hark-icons/signor-media-avatar.png": (320, 320),
    "hark-icons/signor-psicologo-avatar.png": (320, 320),
    "hark-icons/signor-rivendita-avatar.png": (320, 320),
    "hark-icons/signor-studio-avatar.png": (320, 320),
}


class PagesArtifactTest(unittest.TestCase):
    def setUp(self):
        self.site = artifact_directory()
        self.html = (self.site / "index.html").read_text()
        self.css = (self.site / "styles.css").read_text()
        self.page = parse(self.html)

    def test_only_the_public_files_are_uploaded(self):
        workflow = (ROOT / ".github/workflows/pages.yml").read_text()
        self.assertRegex(workflow, r"(?m)^\s*include-hidden-files:\s*true\s*$")
        self.assertEqual(
            {p.relative_to(self.site).as_posix() for p in self.site.rglob("*") if p.is_file()},
            PUBLIC_FILES,
        )

    def test_hark_icons_are_square_pngs_at_the_expected_sizes(self):
        for relative, expected in HARK_ICON_DIMENSIONS.items():
            with self.subTest(icon=relative):
                header = (self.site / relative).read_bytes()[:24]
                self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
                dimensions = (
                    int.from_bytes(header[16:20], "big"),
                    int.from_bytes(header[20:24], "big"),
                )
                self.assertEqual(dimensions, expected)

    def test_homepage_keeps_the_promise_the_right_profile_and_the_contact(self):
        self.assertEqual([h.text() for h in self.page.find_all("h1")], [PROMISE])
        hrefs = [a.attrs.get("href") for a in self.page.find_all("a")]
        for url in (INSTAGRAM_PROFILE, INSTAGRAM_MESSAGE, "/privacy/", "https://strumentini.it/", "https://dichiarazionipubbliche.it/"):
            with self.subTest(link=url):
                self.assertIn(url, hrefs)
        # The old handle no longer exists: one leftover link sends visitors to a dead page.
        self.assertNotIn("domenico.massafraa", self.html)
        ids = {e.attrs["id"] for e in self.page.find_all(attr="id")}
        for href in hrefs:
            if href.startswith("#"):
                self.assertIn(href[1:], ids)
        for img in self.page.find_all("img"):
            with self.subTest(image=img.attrs.get("src")):
                self.assertTrue(img.attrs.get("alt"))
                self.assertTrue((self.site / img.attrs["src"].lstrip("/")).read_bytes().startswith(b"\xff\xd8"))
        og = [m.attrs.get("content") for m in self.page.find_all("meta") if m.attrs.get("property") == "og:image"]
        self.assertEqual(og, ["https://domenicomassafra.it/share.png"])

    def test_privacy_page_tells_visitors_what_is_recorded(self):
        privacy = parse((self.site / "privacy/index.html").read_text()).text()
        for disclosure in ("Umami", "Non usa cookie", "Do Not Track", "GitHub", "Cloudflare", "Garante", "Postiz"):
            with self.subTest(disclosure=disclosure):
                self.assertIn(disclosure, privacy)

    def test_page_uses_only_the_self_hosted_umami_script_remotely(self):
        for source in (self.html, self.css):
            self.assertNotIn("fonts.googleapis", source)
            self.assertNotIn("fonts.gstatic", source)
            self.assertNotRegex(source, r"url\(\s*[\"']?https?:")

        remote_sources = [
            (element.tag, element.attrs.get("src"))
            for element in self.page.find_all()
            if re.match(r"^(https?:)?//", element.attrs.get("src") or "")
        ]
        self.assertEqual(remote_sources, [("script", UMAMI_SCRIPT)])
        analytics = [s for s in self.page.find_all("script") if s.attrs.get("src") == UMAMI_SCRIPT]
        self.assertEqual(len(analytics), 1)
        self.assertIn("defer", analytics[0].attrs)
        self.assertEqual(analytics[0].attrs.get("data-website-id"), UMAMI_WEBSITE_ID)
        self.assertEqual(analytics[0].attrs.get("data-domains"), "domenicomassafra.it")
        self.assertEqual(analytics[0].attrs.get("data-do-not-track"), "true")

        for link in self.page.find_all("link"):
            if link.attrs.get("rel") != "canonical":
                self.assertNotRegex(link.attrs.get("href", ""), r"^(https?:)?//")

        # Every local reference (stylesheet, script, image, font, icon) resolves to a published file.
        references = [m.strip("\"'") for m in re.findall(r"url\(([^)]+)\)", self.css)]
        for element in self.page.find_all():
            for attr in ("src", "href"):
                value = element.attrs.get(attr) or ""
                if value.startswith("/") and not value.startswith("//"):
                    references.append(value.split("#")[0].split("?")[0])
        self.assertIn("/styles.css", references)
        for reference in references:
            with self.subTest(reference=reference):
                target = self.site / reference.lstrip("/")
                target = target / "index.html" if reference.endswith("/") else target
                self.assertTrue(target.is_file(), f"{reference} is not in site/")

        for font in ("archivo.woff2",):
            self.assertTrue((self.site / "fonts" / font).read_bytes().startswith(b"wOF2"))
        self.assertIn("SIL OPEN FONT LICENSE", (self.site / "fonts/OFL.txt").read_text().upper())

    def test_brand_colours_match_the_canon_and_stay_readable(self):
        tokens = root_tokens(self.css)
        self.assertEqual(tokens, CANON_TOKENS)
        for foreground, background in (("--bianco", "--rosso"), ("--nero", "--bianco")):
            with self.subTest(foreground=foreground, background=background):
                self.assertGreaterEqual(contrast_ratio(tokens[foreground], tokens[background]), 4.5)

    def test_public_routes_and_private_repository_paths(self):
        handler = functools.partial(QuietHandler, directory=str(self.site))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f"http://127.0.0.1:{server.server_port}"
                for path in (
                    "/",
                    "/styles.css",
                    "/favicon.svg",
                    "/share.png",
                    "/privacy/",
                    "/terms/",
                    "/fonts/archivo.woff2",
                    "/robots.txt",
                    "/sitemap.xml",
                    "/dstack-drive/",
                    "/dstack-drive/privacy/",
                ):
                    with self.subTest(path=path), urlopen(base + path) as response:
                        self.assertEqual(response.status, 200)
                        self.assertTrue(response.read())
                with urlopen(base + "/sitemap.xml") as response:
                    sitemap = response.read().decode("utf-8")
                self.assertIn("https://domenicomassafra.it/dstack-drive/", sitemap)
                self.assertIn("https://domenicomassafra.it/dstack-drive/privacy/", sitemap)
                with urlopen(base + "/dstack-drive/privacy/") as response:
                    privacy = response.read().decode("utf-8")
                for disclosure in (
                    "nome di ciascun destinatario", "modelli generalizzati",
                    "Google API Services User Data Policy",
                    "Google Workspace User Data and Developer Policy",
                    "conferma esplicita", "localmente sul computer", "gateway o proxy",
                    "file di configurazione rclone cifrato",
                    "Non vengono creati indici, database o copie permanenti",
                    "HTTPS", "SSH/SCP", "non un limite tecnico dello scope o del token",
                    "allowlist dei provider cloud è attualmente vuota",
                    "retention sconosciuta o indefinita comporta il blocco",
                    "La creazione di link pubblici è bloccata", "nuova autorizzazione con PKCE",
                ):
                    self.assertIn(disclosure, privacy)
                self.assertNotIn("100 anni", privacy)
                for path in ("/app.js", "/README.md", "/docs/domain-cutover.md", "/scripts/domain-status.sh"):
                    with self.subTest(path=path), self.assertRaises(HTTPError) as error:
                        urlopen(base + path)
                    self.assertEqual(error.exception.code, 404)
                    error.exception.close()
            finally:
                server.shutdown()
                thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
