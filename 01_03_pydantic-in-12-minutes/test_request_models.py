import unittest
from pydantic import ValidationError
from request_models import FilteredSearchRequest, SearchRequest, SearchResult, search_help_center


class RequestTests(unittest.TestCase):
    def test_dataclass_does_not_validate(self):
        self.assertEqual(SearchResult('KB-1', 'Title', 'high').score, 'high')

    def test_dataclass_generates_repr_and_eq(self):
        result = SearchResult('KB-1', 'Title', 0.5)
        self.assertEqual(repr(result), "SearchResult(article_id='KB-1', title='Title', score=0.5)")
        self.assertEqual(result, SearchResult('KB-1', 'Title', 0.5))

    def test_tool_returns_dataclass_results_up_to_max_results(self):
        results = search_help_center('refund', max_results=1)
        self.assertEqual(results, [SearchResult('KB-101', 'Refund policy', 0.92)])

    def test_misspelled_field_is_missing_and_extra(self):
        with self.assertRaises(ValidationError) as caught:
            SearchRequest.model_validate({'text': 'refund', 'max_result': 3})
        types = [(issue['loc'], issue['type']) for issue in caught.exception.errors()]
        self.assertEqual(types, [(('max_results',), 'missing'), (('max_result',), 'extra_forbidden')])

    def test_json_in_and_out(self):
        request = SearchRequest.model_validate_json('{"text": " refund ", "max_results": 3}')
        self.assertEqual(request.model_dump_json(), '{"text":"refund","max_results":3}')
        with self.assertRaises(ValidationError):
            SearchRequest.model_validate_json('{"text": "refund", "max_results": "3"}')

    def test_lax_mode_converts_numeric_string(self):
        request = SearchRequest.model_validate({'text': 'refund', 'max_results': '3'}, strict=False)
        self.assertEqual(request.max_results, 3)

    def test_strict_model_accepts_valid_data_and_strips_text(self):
        request = SearchRequest.model_validate({'text': '  refund ', 'max_results': 3})
        self.assertEqual(request.model_dump(), {'text': 'refund', 'max_results': 3})

    def test_bad_type_empty_blank_extra_field_and_range_fail(self):
        for data in ({'text': 'refund', 'max_results': '3'},
                     {'text': '', 'max_results': 3},
                     {'text': '   ', 'max_results': 3},
                     {'text': 'refund', 'max_results': 0},
                     {'text': 'refund', 'max_results': 11},
                     {'text': 'refund', 'max_results': 3, 'extra': True}):
            with self.subTest(data=data), self.assertRaises(ValidationError):
                SearchRequest.model_validate(data)

    def test_all_field_errors_are_reported_together(self):
        with self.assertRaises(ValidationError) as caught:
            SearchRequest.model_validate({'text': '   ', 'max_results': 50, 'debug': True})
        types = [(issue['loc'], issue['type']) for issue in caught.exception.errors()]
        self.assertEqual(types, [(('text',), 'value_error'),
                                 (('max_results',), 'less_than_equal'),
                                 (('debug',), 'extra_forbidden')])

    def test_subclass_inherits_rules_and_adds_optional_fields(self):
        request = FilteredSearchRequest.model_validate({'text': ' refund ', 'max_results': 2})
        self.assertEqual(request.model_dump(), {'text': 'refund', 'max_results': 2,
                                                'category': None, 'years': None})
        for data in ({'text': 'refund', 'max_results': '2'},
                     {'text': '   ', 'max_results': 2},
                     {'text': 'refund', 'max_results': 2, 'colour': 'blue'}):
            with self.subTest(data=data), self.assertRaises(ValidationError):
                FilteredSearchRequest.model_validate(data)

    def test_nested_model_and_cross_field_rule(self):
        request = FilteredSearchRequest.model_validate(
            {'text': 'refund', 'max_results': 2, 'years': {'start': 2024, 'end': 2026}})
        self.assertEqual((request.years.start, request.years.end), (2024, 2026))
        with self.assertRaises(ValidationError) as caught:
            FilteredSearchRequest.model_validate(
                {'text': 'refund', 'max_results': 2, 'years': {'start': 2026, 'end': 2024}})
        self.assertEqual(caught.exception.errors()[0]['loc'], ('years',))
        with self.assertRaises(ValidationError) as caught:
            FilteredSearchRequest.model_validate(
                {'text': 'refund', 'max_results': 2, 'years': {'start': '2024', 'end': 2026}})
        self.assertEqual(caught.exception.errors()[0]['loc'], ('years', 'start'))

    def test_assignment_validation_only_when_enabled(self):
        filtered = FilteredSearchRequest(text='refund', max_results=2)
        with self.assertRaises(ValidationError):
            filtered.max_results = 50
        plain = SearchRequest(text='refund', max_results=2)
        plain.max_results = 50
        self.assertEqual(plain.max_results, 50)

    def test_model_copy_update_skips_validation(self):
        copied = SearchRequest(text='refund', max_results=2).model_copy(update={'max_results': 500})
        self.assertEqual(copied.max_results, 500)
        with self.assertRaises(ValidationError):
            SearchRequest.model_validate(copied.model_dump())

    def test_json_schema_carries_the_rules(self):
        schema = SearchRequest.model_json_schema()
        self.assertEqual(schema['required'], ['text', 'max_results'])
        self.assertFalse(schema['additionalProperties'])
        self.assertEqual(schema['properties']['max_results']['maximum'], 10)
        self.assertEqual(schema['properties']['text']['minLength'], 1)

    def test_demo_scripts_run(self):
        import contextlib, io, runpy
        for script in ('demo.py', 'more_examples.py'):
            with self.subTest(script=script), contextlib.redirect_stdout(io.StringIO()):
                runpy.run_path(script)


if __name__ == '__main__':
    unittest.main()
