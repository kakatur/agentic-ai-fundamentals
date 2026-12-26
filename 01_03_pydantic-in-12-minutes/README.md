# Pydantic in 12 Minutes: Structure and Validate LLM Tool Calls

**Pydantic** is a Python library that uses type hints to structure and validate data. It is one of the most widely used Python libraries; FastAPI, the OpenAI and Anthropic Python SDKs, LangChain, and Pydantic AI all build on it.

This lesson covers Pydantic feature by feature with one example. An agent calls a tool named `search_help_center` with two arguments: `text`, a string, and `max_results`, an integer from 1 to 10. Sometimes the model makes a small slip, such as sending `max_results` as the string `"3"` instead of the integer `3`. A Pydantic model holds these arguments and checks them before the tool runs. The lesson ends with dataclasses, which hold data your own code creates. The code runs locally without an AI model.

## A simple Pydantic model

```python
class SearchRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    text: str = Field(min_length=1)
    max_results: int = Field(ge=1, le=10)
```

- A **class** is a blueprint for objects. Each object created from it is an **instance**, and the values it holds are its **attributes**.
- `SearchRequest` **inherits** from `BaseModel`: it starts with everything the parent class has, including Pydantic's validation engine.
- Each line with a type hint, such as `text: str`, declares a **field**. Pydantic reads the hints and checks the data against them when you create an instance.

`SearchRequest(text="refund policy", max_results=3)` creates an instance. Read the values as attributes, such as `request.max_results`. Printing the instance shows its fields: `SearchRequest(text='refund policy', max_results=3)`.

## Field constraints

`Field` adds rules beyond the type:

- `min_length=1` requires at least one character in `text`.
- `ge=1, le=10` means greater than or equal to 1, and less than or equal to 10.

`SearchRequest(text="refund policy", max_results=50)` raises `ValidationError` with the error type `less_than_equal`.

## Strict mode and lax mode

What happens to the string `"3"`? `SearchRequest` sets `strict=True` in `model_config`, so **strict mode** rejects it with the error type `int_type`.

By default, though, Pydantic runs in **lax mode** and attempts **coercion**: converting a value to the expected type when the conversion is safe. To accept the string, pass `strict=False` for that one call, and `"3"` becomes the integer `3`.

```python
raw = {"text": "refund policy", "max_results": "3"}
SearchRequest.model_validate(raw)                            # ValidationError: int_type
SearchRequest.model_validate(raw, strict=False).max_results  # 3 (int)
```

`model_validate(data)` takes a dictionary and returns a model instance or raises `ValidationError`.

Strict mode is safer when a wrong type points to a real problem upstream. Lax mode is convenient when values commonly arrive as text, such as HTML form fields or query parameters. You can set strictness for a whole model, a single field (`Field(strict=True)`), or a single call (`strict=` on `model_validate`). Choose it deliberately; do not assume the two modes behave the same.

## Reject unknown fields

By default, Pydantic ignores fields it does not recognize, so a misspelled field name is dropped without an error. `extra="forbid"` makes an unknown field an error. With `{"text": "refund policy", "max_result": 3}`, Pydantic reports two problems: `max_results` is `missing`, and `max_result` is `extra_forbidden`.

## Add your own rule with a field validator

A text of three spaces passes `min_length=1`, but it is useless as a search query. A custom validator handles rules that the built-in constraints cannot:

```python
@field_validator("text")
@classmethod
def text_must_not_be_blank(cls, value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("text must not be blank")
    return cleaned
```

- `@field_validator("text")` runs the method for the `text` field.
- It is a class method because Pydantic calls it on the class, before any instance exists.
- By default it runs **after** Pydantic's own checks (`mode="after"`), so `value` is already a string. Use `mode="before"` to see the raw input before conversion.
- A `ValueError` raised inside becomes part of the `ValidationError`.
- Always return the value. A validator that forgets `return` returns `None`, and the field silently becomes `None`.

The validator also cleans the value: `"  refund policy "` is stored as `"refund policy"`.

## Read every error at once

Pydantic checks every field and collects all problems in one `ValidationError`, instead of stopping at the first:

```python
SearchRequest.model_validate({"text": "   ", "max_results": 50, "debug": True})
```

```text
3 errors in one ValidationError:
  text         value_error      Value error, text must not be blank
  max_results  less_than_equal  Input should be less than or equal to 10
  debug        extra_forbidden  Extra inputs are not permitted
```

`error.errors()` returns one dictionary per problem. `loc` is the location of the field, `type` is a stable error code your code can branch on, and `msg` is a readable message. In agent applications, some frameworks send these messages back to the LLM so it can correct its tool call and retry. Each error dictionary also includes the rejected `input`; avoid logging or displaying it when it may contain sensitive data.

A validated type and range do not guarantee the query is accurate or safe to run in every context. Add the rules your application needs.

## Parse the agent's JSON directly

Many LLM APIs return tool-call arguments as a JSON string. `model_validate_json` parses and validates it in one step:

```python
arguments = '{"text": "refund policy", "max_results": 3}'
request = SearchRequest.model_validate_json(arguments)
```

The same rules apply: in strict mode, `"max_results": "3"` is still rejected. Lesson 1.4 covers malformed JSON and other parsing errors.

## Generate the tool's JSON Schema

`SearchRequest.model_json_schema()` describes the same rules as JSON Schema: required fields, `minLength`, `minimum`, `maximum`, and `additionalProperties: false`. Many LLM APIs accept a JSON Schema to describe a tool's parameters, so `SearchRequest` can do two jobs: tell the LLM what arguments to send, and then check what the LLM sends back. Check your provider's documentation for the schema features it supports.

## Convert to a dict or JSON

`model_dump()` turns a valid model into a Python dictionary, and `model_dump_json()` turns it into a JSON string, ready to log, store, or send to another service:

```text
model_dump():      {'text': 'refund policy', 'max_results': 3}
model_dump_json(): {"text":"refund policy","max_results":3}
```

## Dataclasses: data your own code creates

The tool returns its results as dataclasses:

```python
@dataclass
class SearchResult:
    article_id: str
    title: str
    score: float
```

`@dataclass` is a **decorator**: it takes the class below it and adds behavior. It reads the annotated fields and generates `__init__`, `__repr__` (a readable printout), and `__eq__` (instances with equal field values compare equal). A dataclass is part of the standard library, so there is nothing to install.

A dataclass does not check types at runtime. `SearchResult("KB-999", "Unchecked", "high")` stores the string `"high"` as the score. A type checker such as mypy can flag a mismatch written in your source code, but it cannot see data that arrives while the program runs.

**Which one to use:** Use a Pydantic model at the boundary, where data comes from outside, such as tool calls, API requests, or config files. Use a dataclass for data your own code creates, where the values are already trusted. Many applications use both: Pydantic checks the data as it comes in, and the clean values move through the app in dataclasses.

## Beyond the video

`more_examples.py` covers behavior that is useful in real applications but not shown in the video.

**Inherit from your own model.** `FilteredSearchRequest(SearchRequest)` inherits the fields, the strict configuration, and the blank-text validator, then adds two optional fields. Its own `model_config` is merged with the parent's.

**Nested models.** `years: YearRange | None` holds another model. A nested dictionary such as `{"start": 2024, "end": 2026}` becomes a `YearRange` instance. An error inside it reports the full path, such as `('years', 'start')`.

**Cross-field rules.** A field validator sees one field. `@model_validator(mode="after")` receives the whole model, so `YearRange` can check that `start` is not after `end`. It must return `self`.

**Assignment is not checked by default.** Changing `request.max_results = 50` after validation succeeds on `SearchRequest`. `FilteredSearchRequest` sets `validate_assignment=True`, so the same assignment raises `ValidationError`. Similarly, `model_copy(update=...)` does not validate the updated values; validate the result again if the update comes from outside your code.

**Drop empty values.** `model_dump(exclude_none=True)` leaves out fields whose value is `None`.

## Interview questions

- **Basic: In lax mode, what does each call return? What changes in strict mode?**

  ```python
  class Search(BaseModel):
      max_results: int

  Search.model_validate({"max_results": "3"})   # max_results=3
  Search.model_validate({"max_results": 3.5})   # ValidationError: int_from_float
  Search.model_validate({"max_results": True})  # max_results=1
  ```

  Lax mode converts a value when no information is lost. `"3"` becomes `3`, and `True` becomes `1`. `3.5` is rejected because converting it would drop the fraction. In strict mode, all three are rejected with `int_type`, because only a real integer is accepted.

- **Intermediate: This validator should strip spaces from `text`. What does `Request(text=" hi ")` produce, and why?**

  ```python
  class Request(BaseModel):
      text: str

      @field_validator("text")
      @classmethod
      def strip_text(cls, value: str) -> str:
          value = value.strip()

  Request(text=" hi ")  # Request(text=None)
  ```

  `text` becomes `None`, and you get no error. The method strips the spaces but never returns the result. In Python, a function without a `return` statement gives back `None`, and Pydantic saves that `None` as `text`. The fix is to add `return value`.

- **Intermediate: Why does this dataclass fail, and how do you fix it?**

  ```python
  @dataclass
  class Ticket:
      tags: list[str] = []
  # ValueError: mutable default <class 'list'> for field tags is not allowed: use default_factory
  ```

  A default value is created once, when the class is defined. A list default would be shared by every instance, so appending to one ticket's tags would change them all. The dataclass decorator refuses mutable defaults such as lists, dictionaries, and sets. Use `field(default_factory=list)`, which creates a new list for each instance.

- **Advanced: In this Pydantic model, what happens when you create a `User` with only a name?**

  ```python
  class User(BaseModel):
      name: str
      nickname: str | None

  User(name="Ana")  # ValidationError: nickname  Field required
  ```

  It raises `ValidationError` because `nickname` is missing. `str | None` (also written `Optional[str]`) means the value may be `None`; it does not make the field optional. In Pydantic 2, a field without a default is required. Add a default to make it optional:

  ```python
  nickname: str | None = None
  User(name="Ana")  # nickname=None
  ```

## Run and test

Requires Python 3.10 or newer and Pydantic 2. The commands below create a local environment; activation shown for macOS/Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python demo.py
python more_examples.py
python -m unittest -v
```

`demo.py` prints one section per step of the video, in order: a simple Pydantic model, field constraints, strict mode, lax mode, unknown fields, the custom validator, every error at once, JSON from the agent, the JSON Schema, conversion to a dict or JSON, and the dataclass.

Try changing `max_results` to `0`, `11`, and `"3"`, and `text` to `""` and `"   "`. Predict each error before running the demo. The code was checked with Pydantic 2.14.4.

References: Pydantic models [https://docs.pydantic.dev/latest/concepts/models/]; Pydantic fields [https://docs.pydantic.dev/latest/concepts/fields/]; Pydantic strict mode [https://docs.pydantic.dev/latest/concepts/strict_mode/]; Pydantic validators [https://docs.pydantic.dev/latest/concepts/validators/]; Pydantic JSON parsing [https://docs.pydantic.dev/latest/concepts/json/]; Pydantic serialization [https://docs.pydantic.dev/latest/concepts/serialization/]; Pydantic JSON Schema [https://docs.pydantic.dev/latest/concepts/json_schema/]; Python dataclasses [https://docs.python.org/3/library/dataclasses.html].
