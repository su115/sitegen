from unittest import TestCase
from unittest.mock import Mock

from sitegen.core.validate_json import SchemaError, SchemaValidator

PATH = "sitegen.core.validate_json"


SCHEMA = Mock()
SCHEMA.read_text.return_value = """{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "User",
  "type": "object",
  "properties": {
    "id": {
      "type": "integer",
      "example": 123
    },
    "name": {
      "type": "string",
      "example": "John"
    },
    "active": {
      "type": "boolean",
      "example": true
    },
    "tags": {
      "type": "array",
      "items": {
        "type": "string"
      },
      "example": ["demo", "test"]
    }
  },
  "required": ["id", "name", "active", "tags"],
  "additionalProperties": false
}"""


class SchemaValidatorTest(TestCase):
    def test_without_issue(self):
        data = {"id": 123, "name": "John", "active": True, "tags": ["demo", "test"]}
        validator = SchemaValidator(print_err=True)

        result = validator.verify_json_by_path(SCHEMA, data)

        self.assertIsNone(result)

    def test_with_issue(self):
        data = {
            "id": 123,
            "name": False,
            "active": True,
            "tags": ["demo", "test"],
        }
        validator = SchemaValidator(5, print_err=True)

        with self.assertRaises(SchemaError):
            validator.verify_json_by_path(SCHEMA, data)

    def test_with_issue_additional_properties(self):
        data = {"id": 123, "name": "Error", "active": True, "tags": ["demo", "test"], "not_expected": 13}
        validator = SchemaValidator(5, print_err=True)

        with self.assertRaises(SchemaError):
            validator.verify_json_by_path(SCHEMA, data)

    def test_exception_message_additional_properties(self):
        data = {"id": 123, "name": "Error", "active": True, "tags": ["demo", "test"], "not_expected": 13}
        msg = """Additional properties are not allowed (\'not_expected\' was unexpected)"""
        validator = SchemaValidator(5, print_err=True)

        try:
            validator.verify_json_by_path(SCHEMA, data)
        except SchemaError as e:
            self.assertEqual(msg, e.message)

    def test_exception_message(self):
        data = {
            "id": 123,
            "name": False,
            "active": True,
            "tags": ["demo", "test"],
        }
        msg = "False is not of type 'string'"
        validator = SchemaValidator(5, print_err=True)

        try:
            validator.verify_json_by_path(SCHEMA, data)
        except SchemaError as e:
            self.assertEqual(msg, e.message)



    def test_additional_properties_error_path_and_line(self):
        data = {
            "id": 123,
            "name": "John",
            "active": True,
            "tags": ["demo", "test"],
            "not_expected": 13,
        }

        validator = SchemaValidator(5, print_err=True)

        with self.assertRaises(SchemaError) as context:
            validator.verify_json_by_path(SCHEMA, data)

        error = context.exception

        self.assertEqual(error.path, ["not_expected"])
        self.assertEqual(error.error_line, 9)

        # Repeated calls must not mutate the error path.
        error.print_context()
        error.print_context()

        self.assertEqual(error.path, ["not_expected"])
        self.assertEqual(error.error_line, 9)



    def test_with_issue_nested_additional_properties(self):
        schema = {
            "type": "object",
            "properties": {
                "config": {
                    "type": "object",
                    "properties": {
                        "enabled": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
            },
            "required": ["config"],
            "additionalProperties": False,
        }

        data = {
            "config": {
                "enabled": True,
                "unexpected": 13,
            },
        }

        validator = SchemaValidator(5, print_err=True)

        with self.assertRaises(SchemaError) as context:
            validator.verify_json(schema, data)

        error = context.exception

        self.assertEqual(error.path, ["config", "unexpected"])
        self.assertEqual(error.error_line, 4)

        error.print_context()
        error.print_context()

        self.assertEqual(error.path, ["config", "unexpected"])
        self.assertEqual(error.error_line, 4)

