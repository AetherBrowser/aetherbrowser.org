#!/usr/bin/env python3
"""Fill templates/{layout,home,download,about,governance,contact,contributing,coc,gate}.html from i18n/*.json."""

import argparse
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://aetherbrowser.org"
RELEASE = "https://github.com/AetherBrowser/aether/releases/latest/download"
FALLBACK = "en"
PAGES = ("home", "download", "about", "governance", "contact", "contributing", "coc")
TOKEN = re.compile(r"\{\{\s*(#each|/each)?\s*([^{}]*?)\s*\}\}")

PAGE_FILES = {
    "home": "home.html",
    "download": "download.html",
    "about": "about.html",
    "governance": "governance.html",
    "contact": "contact.html",
    "contributing": "contributing.html",
    "coc": "coc.html",
}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def outline(value):
    """Comparable structure: dict keys, and list lengths with the first item's shape."""
    if isinstance(value, dict):
        return {key: outline(child) for key, child in value.items()}
    if isinstance(value, list):
        if not value:
            return ["empty"]
        return [outline(value[0]), len(value)]
    return "str"


def lookup(ctx, path):
    if path == ".":
        return ctx["."]
    current = ctx
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            raise KeyError(path)
        current = current[part]
    return current


def find_close(template, start):
    depth = 1
    pos = start
    while depth:
        opened = re.search(r"\{\{\s*#each\b", template[pos:])
        closed = re.search(r"\{\{\s*/each\s*\}\}", template[pos:])
        if not closed:
            raise ValueError("unclosed {{#each}}")
        open_at = pos + opened.start() if opened else None
        close_at = pos + closed.start()
        if open_at is not None and open_at < close_at:
            depth += 1
            pos = pos + opened.end()
        else:
            depth -= 1
            if depth == 0:
                return close_at, pos + closed.end()
            pos = pos + closed.end()
    raise ValueError("unclosed {{#each}}")


def render(template, ctx):
    out = []
    index = 0
    while True:
        match = TOKEN.search(template, index)
        if not match:
            out.append(template[index:])
            break
        out.append(template[index:match.start()])
        kind, path = match.group(1), match.group(2).strip()
        if kind == "/each":
            raise ValueError("unexpected {{/each}}")
        if kind == "#each":
            inner_end, token_end = find_close(template, match.end())
            inner = template[match.end():inner_end]
            for item in lookup(ctx, path):
                if isinstance(item, dict):
                    scope = {**ctx, **item}
                else:
                    scope = {**ctx, ".": item}
                out.append(render(inner, scope))
            index = token_end
            continue
        value = lookup(ctx, path)
        out.append("" if value is None else str(value))
        index = match.end()
    return "".join(out)


def normalize_prefix(value):
    value = (value or "").strip()
    if value in ("", "/"):
        return ""
    return "/" + value.strip("/")


def href(lang, page, prefix):
    path = f"/{lang}/" if page == "home" else f"/{lang}/{page}/"
    return f"{prefix}{path}"


def languages(codes, names, page, prefix):
    items = []
    for code in codes:
        items.append(
            {
                "code": code,
                "name": names[code],
                "label": code.upper(),
                "flag": f"{prefix}/assets/img/flags/{code}.svg",
                "href": href(code, page, prefix),
                "current": "",
                "button": "primary" if code == FALLBACK else "ghost",
            }
        )
    return items


def page_context(lang, messages, codes, names, page, downloads, contacts, prefix):
    ctx = dict(messages)
    ctx.update(
        {
            "lang": lang,
            "prefix": prefix,
            "title": lookup(messages, f"{page}.title"),
            "description": lookup(messages, f"{page}.description"),
            "keywords": lookup(messages, f"{page}.keywords"),
            "href_home": href(lang, "home", prefix),
            "href_download": href(lang, "download", prefix),
            "href_about": href(lang, "about", prefix),
            "href_governance": href(lang, "governance", prefix),
            "href_contact": href(lang, "contact", prefix),
            "href_contributing": href(lang, "contributing", prefix),
            "href_coc": href(lang, "coc", prefix),
            "download_current": ' aria-current="page"' if page == "download" else "",
            "about_current": ' aria-current="page"' if page == "about" else "",
            "governance_current": ' aria-current="page"' if page == "governance" else "",
            "contact_current": ' aria-current="page"' if page == "contact" else "",
            "contributing_current": ' aria-current="page"' if page == "contributing" else "",
            "coc_current": ' aria-current="page"' if page == "coc" else "",
            "canonical": SITE + href(lang, page, ""),
            "extra_script": f'\n  <script src="{prefix}/assets/js/release.js"></script>' if page == "download" else "",
        }
    )
    ctx["languages"] = languages(codes, names, page, prefix)
    for item in ctx["languages"]:
        if item["code"] == lang:
            item["current"] = ' aria-current="true"'
            ctx["lang_flag"] = item["flag"]
            ctx["lang_code"] = item["label"]
            ctx["lang_name"] = item["name"]
    ctx["alternates"] = [{"hreflang": code, "href": SITE + href(code, page, "")} for code in codes]
    ctx["alternates"].append({"hreflang": "x-default", "href": SITE + "/"})
    ctx["downloads"] = [
        {
            **item,
            "platform_attr": f' data-platform="{item["platform"]}"' if item["platform"] else "",
            "url": f"{RELEASE}/{item['file']}",
            "sha_url": f"{RELEASE}/{item['file']}.sha256",
            "suggest": messages["download"]["suggest"],
            "fallback": messages["download"]["fallback"],
            "sha": messages["download"]["sha"],
        }
        for item in downloads
    ]
    ctx["contacts"] = [
        {**messages["contact"]["cards"][item["id"]], "url": item["url"]} for item in contacts
    ]
    return ctx


def write_seo(output, codes):
    urls = []
    for page in PAGES:
        alternates = "".join(
            f'\n    <xhtml:link rel="alternate" hreflang="{code}" href="{SITE}{href(code, page, "")}"/>'
            for code in codes
        )
        alternates += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>'
        for code in codes:
            loc = SITE + href(code, page, "")
            urls.append(
                "  <url>\n"
                f"    <loc>{loc}</loc>{alternates}\n"
                "  </url>"
            )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (output / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (output / "robots.txt").write_text(
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {SITE}/sitemap.xml\n",
        encoding="utf-8",
    )
    lines = [
        "# Aether Browser",
        "",
        "> Aether is an application browser built on the Servo engine.",
        "",
        "The site is available in English, French, and German. "
        "Language gates at the root of each path are not content pages.",
        "",
        "## Pages",
        "",
    ]
    labels = {
        "home": "Home",
        "download": "Download",
        "about": "About",
        "governance": "Governance",
        "contact": "Contact",
        "contributing": "Contributing",
        "coc": "Code of conduct",
    }
    for page in PAGES:
        lines.append(f"- [{labels[page]}]({SITE}{href(FALLBACK, page, '')})")
    lines += [
        "",
        "## Also",
        "",
        "- [Servo book](https://book.aetherbrowser.org/)",
        "- [Source](https://github.com/AetherBrowser/aether)",
        "",
    ]
    (output / "llms.txt").write_text("\n".join(lines), encoding="utf-8")


def copy_assets(output):
    if output.resolve() == ROOT.resolve():
        return
    dest = output / "assets"
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(ROOT / "assets", dest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(ROOT / "_site"))
    parser.add_argument("--pathprefix", default="/")
    args = parser.parse_args()
    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / output
    prefix = normalize_prefix(args.pathprefix)

    templates = ROOT / "templates"
    locale_paths = sorted((ROOT / "i18n").glob("*.json"))
    messages = {path.stem: load_json(path) for path in locale_paths}
    codes = list(messages)
    if FALLBACK not in messages:
        raise SystemExit(f"missing i18n/{FALLBACK}.json")
    expected = outline(messages[FALLBACK])
    for code, text in messages.items():
        if outline(text) != expected:
            raise SystemExit(f"i18n/{code}.json does not match i18n/{FALLBACK}.json")
    downloads = load_json(ROOT / "data" / "downloads.json")
    contacts = load_json(ROOT / "data" / "contacts.json")
    names = {code: text["name"] for code, text in messages.items()}
    layout = (templates / "layout.html").read_text(encoding="utf-8")
    gate = (templates / "gate.html").read_text(encoding="utf-8")

    for code, text in messages.items():
        for page in PAGES:
            partial = (templates / PAGE_FILES[page]).read_text(encoding="utf-8")
            ctx = page_context(code, text, codes, names, page, downloads, contacts, prefix)
            ctx["content"] = render(partial, ctx)
            html = render(layout, ctx)
            folder = output / code if page == "home" else output / code / page
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "index.html").write_text(html, encoding="utf-8")

    for page in PAGES:
        folder = output if page == "home" else output / page
        folder.mkdir(parents=True, exist_ok=True)
        title = "Aether Browser" if page == "home" else page
        html = render(
            gate,
            {
                "langs": ",".join(codes),
                "prefix": prefix,
                "title": title,
                "gate": "Choose a language. With JavaScript, this page follows your saved choice, or the language of your system.",
                "languages": languages(codes, names, page, prefix),
            },
        )
        (folder / "index.html").write_text(html, encoding="utf-8")
    write_seo(output, codes)
    copy_assets(output)
    print("wrote", ", ".join(codes), "to", output)


if __name__ == "__main__":
    main()
