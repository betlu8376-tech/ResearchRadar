import json
from pathlib import Path
from pydantic import BaseModel, Field, HttpUrl, StrictBool, field_validator
from typing import Literal

# data (dict)
# ├── status
# ├── message-type
# ├── message-version
# └── message (dict)
#     ├── total-results
#     ├── items (list)
#     │   ├── [0] (dict)
#     │   │   ├── DOI
#     │   │   ├── title (list)
#     │   │   │   └── [0]
#     │   │   ├── published (dict)
#     │   │   │   └── date-parts (list)
#     │   │   │       └── [0] (list)
#     │   │   │           └── [0]
#     │   │   └── URL
#     │   ├── [1]
#     │   └── [2]
#     ├── items-per-page
#     └── query

SOURCE_PATH = Path(__file__).parent.parent / "data" / "source.json"



class SourceConfig(BaseModel):
    source_id: str=Field(min_length=1)
    name: str=Field(min_length=1)
    type:Literal["api","web"]
    url: HttpUrl
    enabled: StrictBool
    query_param : str=Field(min_length=1)
    limit_param : str=Field(min_length=1)
    fixed_params: dict[str, str | int] = Field(default_factory=dict)
    results_path: list[str | int]=Field(default_factory=list)
    field_mapping: dict[str, list[str | int]]=Field(default_factory=dict)


    @field_validator("source_id")
    @classmethod
    def validate_source_id(cls, value: str) -> str:
        source_id = value.strip().lower()
        if not source_id:
            raise ValueError(f"{source_id} is not a valid source_id")
        return source_id

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        source_name = value.strip()
        if not source_name:
            raise ValueError(f"{source_name} is not a valid name")
        return source_name


def validate_sources(sources: list[dict]) -> list[dict]:
    valid_json = []
    seen_ids = set()
    if not isinstance(sources, list):
        raise ValueError("sources must be a list")
    for source in sources:
        validated_source = SourceConfig.model_validate(source)

        if validated_source.source_id not in seen_ids:
            seen_ids.add(validated_source.source_id)
            valid_json.append(validated_source.model_dump(mode="json"))
        else:
            raise ValueError("Duplicate source_id")
    return valid_json


def load_sources()-> list[dict]:

    file_path = SOURCE_PATH
    text = file_path.read_text(encoding="utf-8")
    sources_json = json.loads(text)
    valid_json = validate_sources(sources_json)
    return valid_json

def get_enabled_sources() -> list[dict]:
    matched_sources = []
    all_sources = load_sources()
    for source in all_sources:
        if source["enabled"]:
            matched_sources.append(source)
    return matched_sources


def get_source_by_id(source_id: str) -> dict | None:
    source_id = source_id.strip().lower()
    if not source_id:
        raise ValueError("source_id is empty")
    all_sources = load_sources()
    for source in all_sources:
        if source["source_id"] == source_id:
            return source
    return None

def save_sources(sources: list[dict]) -> None:
    valid_json = validate_sources(sources)
    sources_text = json.dumps(valid_json, ensure_ascii=False,indent=4)
    SOURCE_PATH.write_text(sources_text, encoding="utf-8")

def add_source(source: dict) -> None:
    sources_json = load_sources()
    sources_json.append(source)
    save_sources(sources_json)

def update_source(source_id: str, updates: dict) -> None:
    allowed_fields = {"name", "type", "url", "enabled", "query_param", "limit_param", "fixed_params","results_path", "field_mapping"}
    if set(updates) - allowed_fields:
        raise ValueError(f"{updates} is not a valid field")
    source_id = source_id.strip().lower()
    if not source_id:
        raise ValueError("source_id is empty")

    sources_json = load_sources()
    for source in sources_json:
        if source["source_id"] == source_id:
            source.update(updates)
            save_sources(sources_json)
            return
    raise ValueError("Source not found")


def delete_source(source_id: str) -> None:
    source_id = source_id.strip().lower()
    if not source_id:
        raise ValueError("source_id is empty")
    sources_json = load_sources()
    for source in sources_json:
        if source["source_id"] == source_id:
            sources_json.remove(source)
            save_sources(sources_json)
            return
    raise ValueError("Source not found")

def set_source_enabled(source_id: str, enabled: bool) -> None:
    update={"enabled": enabled}
    update_source(source_id, update)
