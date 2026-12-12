"""Infer schemas and typed models from JSON samples."""

from .core import infer_one, infer_schema, load_samples, to_pydantic, to_typescript

__version__ = "0.1.0"
__all__ = ["infer_one", "infer_schema", "load_samples", "to_pydantic", "to_typescript"]
