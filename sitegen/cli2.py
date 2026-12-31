from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sitegen.core.config import Config
from sitegen.core.controller import Controller
from sitegen.helpers.helper import filesize
from sitegen.seo.seo_scanner import make_scan

config = Config()
BASE_PATH = Path(__file__).resolve().parent


def _cmd_site_names(_: argparse.Namespace) -> None:  # pragma: no cover
    cont = config.load_config()
    for item in cont.site_names:
        print(item)


def _cmd_build(args: argparse.Namespace) -> None:
    print("Building ...")
    site_path = Path(args.site)
    Controller(config).load_config().build(
        site_name=site_path.name,
        content_data_path=Path(args.data),
        version=args.version,
        prefix=str(site_path.parent),
    )


def _cmd_init(_: argparse.Namespace) -> None:
    print("Initializing...")
    Controller(config).initialize_skeleton()


def _cmd_regenerate(_: argparse.Namespace) -> None:
    print("Regenerating...")
    Controller(config).load_config().regenerate()


def _cmd_size(_: argparse.Namespace) -> None:
    sites_dir = config.load_config().sites_directory
    filesize(sites_dir)


def _cmd_seo_scan(args: argparse.Namespace) -> None:
    make_scan(args.verbose)


def _cmd_completion(args: argparse.Namespace) -> None:  # pragma: no cover
    resource = BASE_PATH / "completions" / f"sitegen_autocompletion.{args.shell}"
    print(resource.read_text(encoding="utf-8"), end="")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sitegen",
        description=("SiteGen — block-based static site generator. A deterministic build system for multi-language websites."),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_names = subparsers.add_parser("site-names", help="List available sites.")
    p_names.set_defaults(func=_cmd_site_names)

    p_build = subparsers.add_parser("build", help="Validate all blocks and build final static HTML site.")
    p_build.add_argument("--site", required=True, help="Site name or path with prefix")
    p_build.add_argument("--data", required=True, help="Path to content data file or directory")
    p_build.add_argument("--version", default="", help="Assets version")
    p_build.set_defaults(func=_cmd_build)

    p_init = subparsers.add_parser("init", help="Initialize basic framework files.")
    p_init.set_defaults(func=_cmd_init)

    p_regen = subparsers.add_parser("regenerate", help="Regenerate all sites, sitemap.xml, and robots.txt.")
    p_regen.set_defaults(func=_cmd_regenerate)

    p_size = subparsers.add_parser("size", help="Get size of files.")
    p_size.set_defaults(func=_cmd_size)

    p_seo = subparsers.add_parser("seo-scan", help="Scan artifacts with SEO rules.")
    p_seo.add_argument("--verbose", action="store_true", help="Verbose output.")
    p_seo.set_defaults(func=_cmd_seo_scan)

    p_completion = subparsers.add_parser("completion", help="Print shell completion script.")
    p_completion.add_argument("shell", choices=["bash"], help="Target shell.")
    p_completion.set_defaults(func=_cmd_completion)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main(sys.argv[1:]))
