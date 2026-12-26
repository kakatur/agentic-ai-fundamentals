"""Validate tool-call data with Pydantic, then hold trusted results in a dataclass."""
from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class SearchRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    text: str = Field(min_length=1)
    max_results: int = Field(ge=1, le=10)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("text must not be blank")
        return cleaned


@dataclass
class SearchResult:
    article_id: str
    title: str
    score: float


def search_help_center(
    text: str,
    max_results: int,
) -> list[SearchResult]:
    """Search the help center articles.

    Args:
        text: Query, at least 1 character.
        max_results: From 1 to 10.
    """
    # A stand-in for a real search: it returns fixed articles.
    articles = [
        SearchResult("KB-101", "Refund policy", 0.92),
        SearchResult("KB-205", "How refunds are paid", 0.71),
    ]
    return articles[:max_results]


# Beyond the video: nested models, cross-field rules, and inherited models.
class YearRange(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    start: int = Field(ge=2000)
    end: int = Field(ge=2000)

    @model_validator(mode="after")
    def start_not_after_end(self) -> "YearRange":
        if self.start > self.end:
            raise ValueError("start must not be after end")
        return self


class FilteredSearchRequest(SearchRequest):
    """Inherits the fields, configuration, and validator of SearchRequest."""
    model_config = ConfigDict(validate_assignment=True)
    category: str | None = None
    years: YearRange | None = None
