"""Infer JSON Schema, Pydantic models, and TypeScript interfaces from samples."""

from __future__ import annotations

import json
from pathlib import Path


def _type_of(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    return "object"


def _merge_schemas(a, b):
    if a == b:
        return a
    types = list(dict.fromkeys([a.get("type"), b.get("type")]))
    types = [t for t in types if t]
    merged = {}
    if len(types) == 1:
        merged["type"] = types[0]
    elif types:
        merged["type"] = types
    if a.get("type") == "object" and b.get("type") == "object":
        props = dict(a.get("properties", {}))
        for key, schema in b.get("properties", {}).items():
            props[key] = _merge_schemas(props[key], schema) if key in props else schema
        merged["properties"] = props
        required = set(a.get("required", [])) & set(b.get("required", []))
        merged["required"] = sorted(required)
    if a.get("type") == "array" and b.get("type") == "array":
        if "items" in a and "items" in b:
            merged["items"] = _merge_schemas(a["items"], b["items"])
        elif "items" in a:
            merged["items"] = a["items"]
        elif "items" in b:
            merged["items"] = b["items"]
    return merged


def infer_schema(samples):
    if not samples:
        return {}
    schema = infer_one(samples[0])
    for sample in samples[1:]:
        schema = _merge_schemas(schema, infer_one(sample))
    return schema


def infer_one(value):
    kind = _type_of(value)
    if kind == "object":
        return {
            "type": "object",
            "properties": {key: infer_one(item) for key, item in value.items()},
            "required": sorted(value.keys()),
            "additionalProperties": False,
        }
    if kind == "array":
        items = {}
        for item in value:
            item_schema = infer_one(item)
            items = _merge_schemas(items, item_schema) if items else item_schema
        return {"type": "array", "items": items}
    return {"type": kind}


def _py_type(schema):
    kind = schema.get("type")
    if isinstance(kind, list):
        return " | ".join(_py_type({"type": item}) for item in kind)
    if kind == "array":
        return f"list[{_py_type(schema.get('items', {}))}]"
    return {
        "string": "str",
        "integer": "int",
        "number": "float",
        "boolean": "bool",
        "object": "dict",
        "null": "None",
    }.get(kind, "object")


def to_pydantic(schema, model_name="InferredModel"):
    if schema.get("type") != "object":
        return (
            "from pydantic import BaseModel\n\n\n"
            f"class {model_name}(BaseModel):\n"
            f"    value: {_py_type(schema)}\n"
        )
    lines = ["from pydantic import BaseModel", "", "", f"class {model_name}(BaseModel):"]
    props = schema.get("properties", {})
    required = set(schema.get("required", []))
    if not props:
        lines.append("    pass")
    for key, prop in props.items():
        annotation = _py_type(prop)
        if key in required:
            lines.append(f"    {key}: {annotation}")
        else:
            lines.append(f"    {key}: {annotation} | None = None")
    return "\n".join(lines) + "\n"


def _ts_type(schema):
    kind = schema.get("type")
    if isinstance(kind, list):
        return " | ".join(_ts_type({"type": item}) for item in kind)
    if kind == "array":
        return f"{_ts_type(schema.get('items', {}))}[]"
    return {
        "string": "string",
        "integer": "number",
        "number": "number",
        "boolean": "boolean",
        "object": "Record<string, unknown>",
        "null": "null",
    }.get(kind, "unknown")


def to_typescript(schema, name="InferredModel"):
    if schema.get("type") != "object":
        return f"export type {name} = {_ts_type(schema)};\n"
    lines = [f"export interface {name} {{"]
    props = schema.get("properties", {})
    required = set(schema.get("required", []))
    for key, prop in props.items():
        optional = "" if key in required else "?"
        lines.append(f"  {key}{optional}: {_ts_type(prop)};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def load_samples(paths):
    samples = []
    for raw in paths:
        path = Path(raw)
        text = path.read_text(encoding="utf-8")
        stripped = text.strip()
        if not stripped:
            continue
        try:
            samples.append(json.loads(stripped))
            continue
        except json.JSONDecodeError:
            pass
        for line in stripped.splitlines():
            if line.strip():
                samples.append(json.loads(line))
    return samples
