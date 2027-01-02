from __future__ import annotations

import sys

from sitegen.core.config import Config
from sitegen.seo.rules import load_rules
from sitegen.seo.seo_core import BaseRule, PageContext, Result


class PageScanner:
    def __init__(self, sconfig: Config, rules: list[BaseRule]) -> None:
        self.sconfig = sconfig
        self.rules: list[BaseRule] = rules
        self.results: list[Result] = []

    def verify(self) -> None:
        root_dir = self.sconfig.sites_directory
        for file_path in root_dir.rglob("*.html"):
            if not file_path.is_file():
                continue

            if str(file_path) in self.sconfig.seo_scanner_exclude:
                continue
            pcon = PageContext().setup(file_path=file_path, site_config=self.sconfig)
            for rule in self.rules:
                self.results += rule.verify(pcon)

    def show(self, verbose: bool = False) -> None:
        if verbose:
            for r in self.results:
                print(r.show_verbose())
        for r in self.results:
            print(r.show_short())
        print(f"Found issues: {len(self.results)}")


def make_scan(verbose: bool = False) -> None:
    sconfig = Config().load_config()

    rules: list[BaseRule] = load_rules()
    pscann = PageScanner(sconfig=sconfig, rules=rules)

    pscann.verify()
    pscann.show(verbose=verbose)

    if pscann.results:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":  # pragma: no cover
    make_scan()
