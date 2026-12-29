from __future__ import annotations

import copy
import shutil
from pathlib import Path
from typing import Any
import tomllib
import yaml

from sitegen.core.validate_json import SchemaValidator

BASE_PATH = Path(__file__).resolve().parent.parent
CONFIG_SCHEMA_PATH = BASE_PATH / "config_schema.json"


class Config:
    js_asset_path: Path
    css_asset_path: Path
    template_directory: Path
    sites_directory: Path
    source_dir: Path

    seo_scanner_exclude: list[str]
    seo_scanner_urls: list[str]
    json_schema_disable: bool
    jinja2_strict: bool
    minify: bool
    auto_comments: bool
    site_url: str

    _data_config: list[dict[str, str]]

    def __init__(self, config_file: str = "sitegen.toml") -> None:
        self.config_file = config_file
        self.config_path = Path(config_file)

    @property
    def data_config(self) -> list[dict[str, str]]:
        return copy.deepcopy(self._data_config)

    @property
    def site_names(self) -> list[str]:
        result = []
        for d in self._data_config:
            site_name = d["prefix"].rstrip("/") + "/" + d["site_name"].lstrip("/")
            result.append(site_name)
        return result

    def check_site_name(self, prefix: str, site_name: str) -> None:
        if not prefix.startswith("/"):
            raise ValueError(f"Invalid prefix: {prefix}")

        fsite_name = prefix.rstrip("/") + "/" + site_name.lstrip("/")
        if fsite_name not in self.site_names:
            msg = f"Site {fsite_name} is not found in {self.config_file}!"
            raise ValueError(msg)

    def load_config(self) -> Config:
        if not self.config_path.exists():
            raise ValueError(f"Config {self.config_file} not found!")
        raw_config_toml = self.config_path.read_text(encoding="utf-8")
        config_yaml = tomllib.loads(raw_config_toml)

        self._validate_schema(config_yaml=config_yaml)
        self._setup_fields(config_yaml=config_yaml)
        return self

    def _validate_schema(self, config_yaml: dict[str, Any]) -> None:
        sc = SchemaValidator(5)
        sc.verify_json_by_path(CONFIG_SCHEMA_PATH, config_yaml)

    def _setup_fields(self, config_yaml: dict[str, Any]) -> None:
        directories = [
            "js_asset_path",
            "css_asset_path",
            "template_directory",
            "sites_directory",
            "source_dir",
        ]
        for directory in directories:
            setattr(self, directory, Path(config_yaml[directory]))

        fields = [
            "json_schema_disable",
            "minify",
            "jinja2_strict",
            "auto_comments",
            "site_url",
        ]
        for field in fields:
            setattr(self, field, config_yaml[field])

        self._check_data_config(config_yaml["data_config"])
        self._data_config = config_yaml["data_config"]
        self.seo_scanner_exclude = config_yaml["seo_scanner_exclude"]
        self.seo_scanner_urls = config_yaml["seo_scanner_urls"]

    def _check_data_config(self, data_config: list[dict[str, str]]) -> None:
        exists = []
        for config_item in data_config:
            item = (config_item["prefix"].rstrip("/"), config_item["site_name"].lstrip("/"))
            if item not in exists:
                exists.append(item)
            else:
                msg = f"Pair site_name={item[1]} and prefix={item[0]} must be unique!"
                raise ValueError(msg)

    def get_data_config_value(self, key: str, site_name: str, prefix: str) -> str:
        for config_item in self._data_config:
            if site_name.lstrip("/") == config_item["site_name"].lstrip("/") and prefix.rstrip("/") == config_item["prefix"].rstrip("/"):
                if key in config_item:
                    return config_item[key]
                msg = f"Key {key} not found in {config_item}."
                raise KeyError(msg)
        msg = f"Pair site_name={site_name} and prefix={prefix} not found!"
        raise ValueError(msg)

    def init(self) -> None:
        if not self.config_path.is_file():
            print(f"Config {self.config_file} not found!")
            shutil.copy(BASE_PATH / "skel/sitegen.toml", self.config_file)
            print(f"Generated: {self.config_path!s} [OK]")

        self.load_config()
        self._create_directories()

    def _create_directories(self) -> None:
        if self.template_directory.exists() or self.sites_directory.exists():
            msg = f"""Please clean up the environment!
{str(self.template_directory)!r} or {str(self.sites_directory)!r} exists!
"""
            raise ValueError(msg)

        self.template_directory.mkdir(exist_ok=True, parents=True)
        self.sites_directory.mkdir(exist_ok=True, parents=True)

        self._create_sym_link()

        shutil.copytree(BASE_PATH / "skel/block", self.template_directory, dirs_exist_ok=True)
        shutil.copytree(BASE_PATH / "skel/json_backbone", "./data", dirs_exist_ok=True)

    def _create_sym_link(self) -> None:
        self.source_dir.mkdir(exist_ok=True, parents=True)
        new_path = self.sites_directory / self.source_dir

        new_path.symlink_to(self.source_dir.resolve(), target_is_directory=True)
