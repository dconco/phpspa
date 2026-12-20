"""MkDocs hook: generate llms.txt + llms-full.txt at build time.

Nothing is committed and nobody updates anything by hand. Every docs
build regenerates both files from docs/**/*.md, so they always match
the published docs. AI tools read these instead of scraping the
JS-rendered site.
"""
import pathlib

HEADER = """# PhpSPA

> Component-based reactive UI library in pure PHP, inspired by React.
> Components are PHP functions returning heredoc strings; tags like
> <HomePage /> call the function at runtime. PhpSPA does not compile
> or translate. Read the raw Markdown below instead of the rendered site.

## Docs (raw Markdown)

"""

def on_post_build(config, **kwargs):
    docs_dir = pathlib.Path(config["docs_dir"])
    site_dir = pathlib.Path(config["site_dir"])
    pages = sorted(docs_dir.rglob("*.md"))

    index = [HEADER]
    full = ["# PhpSPA docs — full text, generated at build time\n"]
    for page in pages:
        rel = page.relative_to(docs_dir)
        text = page.read_text(encoding="utf-8")
        title = next((l[2:].strip() for l in text.splitlines() if l.startswith("# ")), str(rel))
        index.append(f"- [{title}](https://raw.githubusercontent.com/dconco/phpspa/master/docs/{rel.as_posix()})")
        full += ["\n---\n", f"## FILE: docs/{rel.as_posix()}\n", text]

    index += ["", "## Full text", "",
              "- [llms-full.txt](https://phpspa.readthedocs.io/llms-full.txt): every docs page in one plain-text file",
              "", "## Source", "",
              "- [AGENTS.md](https://raw.githubusercontent.com/dconco/phpspa/master/AGENTS.md): architecture map for AI tools",
              "- [Repository](https://github.com/dconco/phpspa)", ""]
    (site_dir / "llms.txt").write_text("\n".join(index), encoding="utf-8")
    (site_dir / "llms-full.txt").write_text("\n".join(full), encoding="utf-8")
