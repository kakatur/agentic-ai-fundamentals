from pydantic import ValidationError
from request_models import SearchRequest, SearchResult, search_help_center


def section(title: str) -> None:
    print(f"\n---- {title} " + "-" * (40 - len(title)))


def show_errors(error: ValidationError) -> None:
    for issue in error.errors():
        print(f"  {issue['loc'][0]:<12} {issue['type']:<16} {issue['msg']}")


section("A simple Pydantic model")
request = SearchRequest(text="refund policy", max_results=3)
print("Created:", repr(request))
print("max_results:", request.max_results)

section("Field constraints")
try:
    SearchRequest(text="refund policy", max_results=50)
except ValidationError as error:
    show_errors(error)

section("Strict mode")
raw = {"text": "refund policy", "max_results": "3"}
try:
    SearchRequest.model_validate(raw)
except ValidationError as error:
    show_errors(error)

section("Lax mode")
lax = SearchRequest.model_validate(raw, strict=False)
print("Stored:", repr(lax.max_results), type(lax.max_results).__name__)

section("Unknown fields")
try:
    SearchRequest.model_validate({"text": "refund policy", "max_result": 3})
except ValidationError as error:
    show_errors(error)

section("Custom validator")
cleaned = SearchRequest(text="  refund policy ", max_results=3)
print("text:", repr(cleaned.text))

section("Every error at once")
try:
    SearchRequest.model_validate({"text": "   ", "max_results": 50, "debug": True})
except ValidationError as error:
    print(error.error_count(), "errors in one ValidationError:")
    show_errors(error)

section("JSON from the agent")
arguments = '{"text": "refund policy", "max_results": 3}'
request = SearchRequest.model_validate_json(arguments)
print("Parsed:", repr(request))

section("JSON Schema for the tool")
schema = SearchRequest.model_json_schema()
print("required:", schema["required"])
print("max_results:", schema["properties"]["max_results"])
print("additionalProperties:", schema["additionalProperties"])

section("Convert to a dict or JSON")
print("model_dump():", request.model_dump())
print("model_dump_json():", request.model_dump_json())

section("Dataclass")
results = search_help_center(request.text, request.max_results)
print("Printed:", results[0])
print("Equal to a copy:", results[0] == SearchResult("KB-101", "Refund policy", 0.92))
unchecked = SearchResult("KB-999", "Unchecked", "high")
print("Stored:", repr(unchecked.score), "(no type check)")
