from unittest import TestCase
from unittest.mock import Mock
import json
from parameterized import parameterized
from sitegen.core.validate_json import SchemaValidator, SchemaError  

PATH = "sitegen.core.validate_json"

SCHEMA = {
  "properties": {
    "orderId": { "type": "string" },
    "status": { "enum": ["pending", "paid", "shipped"] },
    "items": {
      "elements": {
        "properties": {
          "sku": { "type": "string" },
          "quantity": { "type": "uint16" }
        }
      }
    },
    "tags": {
      "values": { "type": "string" }
    }
  },
  "optionalProperties": {
    "notes": { "type": "string", "nullable": True }
  }
}

TEST_CASES = [
    (
        "ok_minimal",
        {
            "orderId": "ORD-100",
            "status": "pending",
            "items": [
                {"sku": "SKU-1", "quantity": 2},
            ],
            "tags": {"env": "prod"},
        },
        None,
        None,
    ),
    (
        "ok_with_optional_notes",
        {
            "orderId": "ORD-101",
            "status": "paid",
            "items": [
                {"sku": "SKU-1", "quantity": 1},
                {"sku": "SKU-2", "quantity": 5},
            ],
            "tags": {},
            "notes": "Fragile",
        },
        None,
        None,
    ),
    (
        "ok_nullable_notes_none",
        {
            "orderId": "ORD-102",
            "status": "shipped",
            "items": [],
            "tags": {"priority": "high"},
            "notes": None,
        },
        None,
        None,
    ),
    (
        "err_wrong_order_id_type",
        {
            "orderId": 12345,
            "status": "pending",
            "items": [{"sku": "SKU-1", "quantity": 1}],
            "tags": {},
        },
        4,
        2,
    ),
    (
        "err_invalid_status_enum",
        {
            "orderId": "ORD-103",
            "status": "cancelled",
            "items": [{"sku": "SKU-1", "quantity": 1}],
            "tags": {},
        },
        7,
        3,
    ),
    (
        "err_item_quantity_negative",
        {
            "orderId": "ORD-104",
            "status": "pending",
            "items": [{"sku": "SKU-1", "quantity": -1}],
            "tags": {},
        },
        20,
        7,
    ),
    (
        "err_tag_value_not_string",
        {
            "orderId": "ORD-105",
            "status": "paid",
            "items": [{"sku": "SKU-1", "quantity": 1}],
            "tags": {"count": 99},
        },
        27,
        11,
    ),
    (
        "err_additional_param",
        {
            "orderId": "ORD-102",
            "status": "shipped",
            "not_expected": "param",
            "items": [],
            "tags": {"priority": "high"},
            "notes": None,
        },
        1,
        4,
    ),
    (
        "err_data_empty_string",
        "",
        2,
        1,
    ),
    (
        "err_data_empty_dict",
        {},
        3,
        1,
        4,
    ),
    (
        "err_data_empty_list",
        [],
        2,
        1,
    ),
]


def name_func(testcase_func, param_num, params):
    return f"{testcase_func.__name__}_{params.args[0]}"

class SchemaValidatorBehaviourTest(TestCase):
    @parameterized.expand(TEST_CASES, name_func=name_func)
    def test_behaviour(self, test_name, data, schema_line_err, data_line_err, err_count=1):
        schema_validator = SchemaValidator(error_scope=5, print_err=True, raise_err=False)

        errs = schema_validator.verify_json(schema_dict=SCHEMA,data=data)

        if test_name.startswith("ok"):
            self.assertFalse(errs)
        else:
            self.assertEqual(err_count,len(errs))
            err = errs[0]
            self.assertEqual( schema_line_err, err.schema_error_line, f'{test_name}-schema_error_line')
            self.assertEqual( data_line_err, err.data_error_line,f'{test_name}-data_error_line')
        


class SchemaValidatorTest(TestCase):
    def test_raises(self):
        schema_validator = SchemaValidator(error_scope=5, print_err=True, raise_err=True)

        with self.assertRaises(SchemaError) as err:
            schema_validator.verify_json(schema_dict=SCHEMA,data="")
            self.assertEqual( 2, err.schema_error_line)
            self.assertEqual( 1, err.data_error_line)

    def test_verify_json_by_path(self):
        data = {
            "orderId": "ORD-100",
            "status": "pending",
            "items": [
                {"sku": "SKU-1", "quantity": 2},
            ],
            "tags": {"env": "prod"},
        }
        schema_path = Mock()
        schema_path.read_text.return_value = json.dumps(SCHEMA,indent=2)
        schema_validator = SchemaValidator(error_scope=5, print_err=True, raise_err=True)

        errs = schema_validator.verify_json_by_path(schema_path=schema_path,data=data) 

        self.assertFalse(errs)
