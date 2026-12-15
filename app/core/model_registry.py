from pathlib import Path

import yaml
from pydantic import ValidationError

from app.schemas.model_registry import ModelRegistryConfig


class ModelRegistryError(Exception):
    pass


def load_model_registry(
    path: Path,
) -> ModelRegistryConfig:

    if not path.exists():
        raise ModelRegistryError(
            f"Model registry not found: {path}"
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file)

        if not isinstance(data, dict):
            raise ModelRegistryError(
                "Invalid model registry structure."
            )

        return ModelRegistryConfig.model_validate(data)

    except yaml.YAMLError as exc:
        raise ModelRegistryError(
            f"Invalid YAML: {exc}"
        ) from exc

    except ValidationError as exc:
        raise ModelRegistryError(
            f"Invalid registry configuration: {exc}"
        ) from exc