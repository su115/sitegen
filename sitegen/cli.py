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


def complete_site_names(incomplete: str) -> list[str]:
    cont = config.load_config()
    return [t for t in cont.site_names if t.startswith(incomplete)]


@app.command(help="List available sites.")
def site_names() -> None:  # pragma: no cover
    cont = config.load_config()
    for item in cont.site_names:
        print(item)


@app.command(help="Validate all blocks and build final static HTML site.")
def build(
    site_name: str = typer.Option(..., "--site", autocompletion=complete_site_names),
    data: str = typer.Option(..., "--data", help="Path to content data file or directory"),
    version: str = typer.Option("", "--version", help="Assets version"),
) -> None:
    print("Building ...")
    sname = str(Path(site_name).name)
    prefix = str(Path(site_name).parent)
    Controller(config).load_config().build(site_name=sname, content_data_path=Path(data), version=version, prefix=prefix)


@app.command(help=("Initialize basic framework files."))
def init() -> None:
    print("Initializing...")
    Controller(config).initialize_skeleton()


@app.command(help=("Regenerate all sites, sitemap.xml, and robots.txt."))
def regenerate() -> None:
    print("Regenerating...")
    Controller(config).load_config().regenerate()


@app.command(help=("Get size of files."))
def size() -> None:
    sites_dir = config.load_config().sites_directory
    filesize(sites_dir)


@app.command(help="Convert images to WebP format.")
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
