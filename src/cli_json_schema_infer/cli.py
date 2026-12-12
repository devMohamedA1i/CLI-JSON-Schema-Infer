"""CLI for cli-json-schema-infer."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import infer_schema, load_samples, to_pydantic, to_typescript


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-json-schema-infer",
        description="Infer schemas, Pydantic models, or TypeScript interfaces from JSON samples.",
    )
    p.add_argument("files", nargs="+", type=Path)
    p.add_argument("--format", choices=["schema", "pydantic", "typescript"], default="schema")
    p.add_argument("--name", default="InferredModel")
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        schema = infer_schema(load_samples(args.files))
        if args.format == "pydantic":
            out = to_pydantic(schema, args.name)
        elif args.format == "typescript":
            out = to_typescript(schema, args.name)
        else:
            out = json.dumps(schema, indent=2) + "\n"
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
