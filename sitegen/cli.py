from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from sitegen.core.config import Config
from sitegen.core.controller import Controller
from sitegen.helpers.converter_webp import convert_directory
from sitegen.helpers.helper import filesize
from sitegen.seo.seo_scanner import make_scan

app = typer.Typer(
    name="sitegen",
    help=(
        "🚀 SiteGen — block-based static site generator\n\n"
        "A deterministic build system for multi-language websites.\n\n"
        "Each site is defined as a JSON block graph and rendered into static HTML.\n"
    ),
    add_completion=True,
    rich_markup_mode="rich",
    pretty_exceptions_enable=False,
)
config = Config()


def get_templates() -> list[dict[str, str]]:
    cont = config.load_config()
    return cont.templates


def complete_template(incomplete: str) -> list[str]:
    templates = [k["template_name"] for k in get_templates()]
    return [t for t in templates if t.startswith(incomplete)]


def complete_lang(ctx: typer.Context, incomplete: str) -> list[str]:
    temp = ctx.params.get("template")

    langs = [k["lang"] for k in get_templates() if k["template_name"] == temp]
    return [lang for lang in langs if lang.startswith(incomplete)]


@app.command(help="List available sites")
def templates() -> None:  # pragma: no cover
    result: dict[str, list[str]] = {}
    for item in get_templates():
        if item["template_name"] not in result:
            result[item["template_name"]] = []
        result[item["template_name"]].append(item["lang"])

    for template_name, langs in result.items():
        print(f"{str(template_name).ljust(30)} {langs}")


@app.command(help="Validate all blocks and build final static HTML site")
def build(
    template: str = typer.Option(..., "--template", autocompletion=complete_template),
    lang: str = typer.Option(..., "--lang", autocompletion=complete_lang),
    data: str = typer.Option(..., "--data", help="Path to content data file or directory"),
    version: str = typer.Option("", "--version", help="Assets version"),
) -> None:
    print("Building ...")
    Controller(config).load_config().build(template_name=template, lang=lang, content_data_path=Path(data), version=version)


@app.command(help=("Initialize basic framework files."))
def init() -> None:
    print("Initializing...")
    Controller(config).initialize_skeleton()


@app.command(help=("Regenerate all sites +sitemap.xml +robots.txt"))
def regenerate() -> None:
    print("Regeneration...")
    Controller(config).load_config().regenerate()


@app.command(help=("Get all filles size."))
def size() -> None:
    sites_dir = config.load_config().sites_directory
    filesize(sites_dir)


@app.command(help="Convert images to WebP format")
def convert(
    directory: Annotated[
        Path,
        typer.Argument(
            help="Directory containing images",
            exists=True,
            file_okay=False,
            dir_okay=True,
            readable=True,
        ),
    ],
    quality: Annotated[
        int,
        typer.Option(
            min=0,
            max=100,
            help="WebP quality (0-100, default: 85)",
        ),
    ] = 85,
) -> None:
    convert_directory(directory, quality)


@app.command(help="Scan artifacts with SEO rules.")
def seo_scan(verbose: Annotated[bool, typer.Option("--verbose", help="Verbose output.")] = False) -> None:
    make_scan(verbose)


if __name__ == "__main__":  # pragma: no cover
    app()
