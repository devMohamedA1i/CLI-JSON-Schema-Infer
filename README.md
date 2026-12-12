# cli-json-schema-infer

Infer strict JSON Schema, Pydantic models, or TypeScript interfaces from sample JSON and NDJSON payloads.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

Starting from examples without a contract is error-prone. This tool merges samples into a schema, tracks required fields, and emits typed models in the target language.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Infer JSON Schema:

```bash
cli-json-schema-infer samples.jsonl --format schema
```

3. Generate Pydantic or TypeScript types:

```bash
cli-json-schema-infer samples.jsonl --format pydantic --name User
cli-json-schema-infer samples.jsonl --format typescript --name User
```

## Architecture

Samples are inferred recursively, then merged: object required fields intersect, property schemas merge, array item schemas merge, and scalar type changes widen to unions. Generators render Pydantic `BaseModel` classes or TypeScript interfaces.

## Usage

```python
from cli_json_schema_infer import infer_schema, to_pydantic

schema = infer_schema([{"id": 1, "name": "Ada"}])
print(to_pydantic(schema, "User"))
```

CLI flags: positional `files`, `--format {schema,pydantic,typescript}`, `--name`, and `--output/-o`.

## License

Apache-2.0. See [LICENSE](LICENSE).
