from cli_json_schema_infer import infer_schema, to_pydantic, to_typescript
from cli_json_schema_infer.cli import main


def test_infer_object_required_intersection():
    schema = infer_schema(
        [
            {"id": 1, "name": "Ada"},
            {"id": 2, "name": "Bob", "active": True},
        ]
    )
    assert schema["required"] == ["id", "name"]
    assert schema["properties"]["id"]["type"] == "integer"
    assert schema["properties"]["active"]["type"] == "boolean"


def test_infer_array_items():
    schema = infer_schema([{"tags": ["a"]}, {"tags": []}])
    assert schema["properties"]["tags"]["items"] == {"type": "string"}


def test_code_generators():
    schema = infer_schema([{"id": 1, "name": "Ada"}])
    assert "class User(BaseModel)" in to_pydantic(schema, "User")
    assert "export interface User" in to_typescript(schema, "User")
    assert "id: number;" in to_typescript(schema, "User")


def test_cli_ndjson(tmp_path, capsys):
    path = tmp_path / "samples.jsonl"
    path.write_text('{"id": 1}\n{"id": 2, "name": "Ada"}\n')
    assert main([str(path), "--format", "typescript", "--name", "Item"]) == 0
    assert "interface Item" in capsys.readouterr().out
