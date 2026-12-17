"""Project configuration.

Two kinds of values live here:
- Dataset definitions (which data the project uses): in datasets.toml, shipped inside the package.
- Settings that differ between machines (for example, where the data folder is): read by
  pydantic-settings from environment variables prefixed SOFTGAUGE_, or from a .env file
  in the current folder. Environment variables take priority over .env.
"""

import tomllib
from importlib.resources import files
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings that vary between machines (laptop, Docker, automated tests)."""

    model_config = SettingsConfigDict(env_prefix="SOFTGAUGE_", env_file=".env", env_file_encoding="utf-8")

    data_dir: Path  # required: there is deliberately no default

    @field_validator("data_dir")
    @classmethod
    def must_be_absolute(cls, value: Path) -> Path:
        # A relative path would depend on the folder the command is run from.
        if not value.is_absolute():
            raise ValueError(f"must be an absolute path, got '{value}'")
        return value


def load_dataset_spec(name: str) -> dict:
    """Return one dataset's entry from datasets.toml."""
    text = files("softgauge").joinpath("datasets.toml").read_text(encoding="utf-8")
    specs = tomllib.loads(text)
    if name not in specs:
        raise KeyError(f"Dataset '{name}' is not in datasets.toml (defined: {sorted(specs)})")
    return specs[name]