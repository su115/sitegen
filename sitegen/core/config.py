from __future__ import annotations

import copy
import shutil
from pathlib import Path

import yaml

from sitegen.core.validate_json import SchemaValidator

BASE_PATH = Path(__file__).resolve().parent.parent
CONFIG_SCHEMA_PATH = BASE_PATH / "config_schema.json"


class Config:
    def __init__(self, config_file: str = "sitegen.yaml") -> None:
        self.config_file = config_file
        self._templates: list[dict[str, str]] = []

        self.template_directory: Path
        self.sites_directory: Path
        self.json_schema_disable: bool = False
        self.minify: bool = False
        self.auto_comments: bool = False
        self.js_asset_path: Path
        self.css_asset_path: Path

        self.build_artifacts: list[Path] = []

    @property
    def templates(self) -> list[dict[str, str]]:
        return copy.deepcopy(self._templates)

    @property
    def data_config(self) -> list[dict[str, str]]:
        return copy.deepcopy(self._data_config)

    def load_config(self) -> Config:
        config_path = Path(self.config_file)
        if not config_path.exists():
            raise ValueError(f"Config {self.config_file} not found!")

        raw_config_yaml = config_path.read_text(encoding="utf-8")
        config_yaml = yaml.safe_load(raw_config_yaml)

        sc = SchemaValidator(5)
        sc.verify_json_by_path(CONFIG_SCHEMA_PATH, config_yaml)

        self.js_asset_path = Path(config_yaml["js_asset_path"])
        self.css_asset_path = Path(config_yaml["css_asset_path"])
        self.template_directory = Path(config_yaml["template_directory"])
        self.sites_directory = Path(config_yaml["sites_directory"])
        self.source_dir = Path(config_yaml["source_dir"])
        self.json_schema_disable = config_yaml["json_schema_disable"]
        self.minify = config_yaml["minify"]
        self.auto_comments = config_yaml["auto_comments"]
        self.site_url = config_yaml["site_url"]

        self._templates = config_yaml["templates"]
        self._data_config = config_yaml["data_config"]

        return self

    def init(self) -> None:
        config_file = Path(self.config_file)
        if not config_file.is_file():
            print(f"Config file not found {str(config_file)!r}!")
            shutil.copy(BASE_PATH / "skel/sitegen.yaml", config_file)
            print("Config file was generated!")

        self.load_config()


if __name__ == "__main__":
    Config().load_config()
