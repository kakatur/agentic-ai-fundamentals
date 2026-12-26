"""Pydantic behavior beyond the video: nesting, cross-field rules, and updates."""
from pydantic import ValidationError
from request_models import FilteredSearchRequest, SearchRequest

# A nested dictionary becomes a nested YearRange model.
request = FilteredSearchRequest.model_validate({
    "text": " refund policy ",
    "max_results": 5,
    "category": "billing",
    "years": {"start": 2024, "end": 2026},
})
print("Nested model:", type(request.years).__name__, request.years)
print("Without None values:", request.model_dump(exclude_none=True))

# A model validator checks a rule that involves more than one field.
try:
    FilteredSearchRequest.model_validate(
        {"text": "refund", "max_results": 5, "years": {"start": 2026, "end": 2024}})
except ValidationError as error:
    issue = error.errors()[0]
    print("Cross-field rule:", issue["loc"], issue["msg"])

# Errors inside a nested model report the full path to the field.
try:
    FilteredSearchRequest.model_validate(
        {"text": "refund", "max_results": 5, "years": {"start": "2024", "end": 2026}})
except ValidationError as error:
    issue = error.errors()[0]
    print("Nested error location:", issue["loc"], issue["type"])

# validate_assignment re-checks a field when code changes it later.
try:
    request.max_results = 50
except ValidationError as error:
    print("Assignment:", error.errors()[0]["type"])

# Without validate_assignment, a later change is not checked.
plain_model = SearchRequest(text="refund", max_results=3)
plain_model.max_results = 50
print("SearchRequest after assignment:", plain_model.max_results)

# model_copy(update=...) skips validation; validate the result again if needed.
copied = SearchRequest(text="refund", max_results=3).model_copy(update={"max_results": 500})
print("model_copy result:", copied.max_results)
try:
    SearchRequest.model_validate(copied.model_dump())
except ValidationError as error:
    print("Revalidated copy:", error.errors()[0]["type"])

