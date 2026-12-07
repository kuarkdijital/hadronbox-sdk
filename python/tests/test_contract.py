"""Contract test: the generated route table, resource methods and error codes match
openapi/public-v1.json, and every generated method works against the spec-derived mock."""

from __future__ import annotations

import inspect
import re
import unittest
from typing import Any

import hadronbox
from hadronbox import API_PREFIX, ERROR_CODES, OPERATIONS, Hadronbox

from .spec_mock import SpecMock, find_spec, load_spec, sample


def snake(name: str) -> str:
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()


@unittest.skipIf(find_spec() is None, "openapi/public-v1.json is only available in the monorepo")
class ContractTest(unittest.TestCase):
    spec: dict[str, Any]

    @classmethod
    def setUpClass(cls) -> None:
        cls.spec = load_spec()

    def spec_operations(self) -> dict[str, tuple[str, str]]:
        found = {}
        for path, item in self.spec["paths"].items():
            for method, op in item.items():
                found[op["operationId"]] = (method.upper(), path)
        return found

    def test_every_sdk_operation_exists_in_the_spec_with_the_same_method_and_path(self) -> None:
        spec_ops = self.spec_operations()
        for op_id, operation in OPERATIONS.items():
            with self.subTest(op_id):
                self.assertEqual(op_id, operation.id)
                self.assertIn(op_id, spec_ops)
                self.assertEqual(spec_ops[op_id], (operation.method, API_PREFIX + operation.path))
                self.assertEqual(
                    operation.path_params, tuple(re.findall(r"\{([^}]+)\}", operation.path)), "path params in order"
                )

    def test_every_spec_operation_is_covered_by_the_sdk(self) -> None:
        self.assertEqual(set(self.spec_operations()), set(OPERATIONS))

    def test_every_operation_has_a_resource_method(self) -> None:
        client = Hadronbox("hb_live_test", sender=SpecMock(self.spec))
        for op_id in OPERATIONS:
            resource, name = op_id.split(".")
            with self.subTest(op_id):
                self.assertTrue(callable(getattr(getattr(client, snake(resource)), snake(name))))

    def test_error_codes_equal_the_public_catalogue(self) -> None:
        self.assertEqual(list(ERROR_CODES), self.spec["components"]["schemas"]["ErrorCode"]["enum"])

    def test_every_generated_method_round_trips_against_the_spec_mock(self) -> None:
        mock = SpecMock(self.spec)
        client = Hadronbox("hb_live_test", sender=mock)
        for op_id, operation in OPERATIONS.items():
            resource, name = op_id.split(".")
            method = getattr(getattr(client, snake(resource)), snake(name))
            args: list[Any] = []
            kwargs: dict[str, Any] = {}
            for param in list(inspect.signature(method).parameters.values()):
                if param.name in operation.path_params:
                    args.append("sbx_1")
                elif param.name == "body":
                    body_schema = self.spec["paths"][API_PREFIX + operation.path][operation.method.lower()]
                    content = body_schema["requestBody"]["content"]
                    if "application/octet-stream" in content:
                        args.append(b"\x00\x01\xff")
                    else:
                        args.append(sample(self.spec, content["application/json"]["schema"]))
                elif param.kind is inspect.Parameter.KEYWORD_ONLY and param.default is inspect.Parameter.empty:
                    kwargs[param.name] = "workspace/a.txt"
            with self.subTest(op_id):
                result = method(*args, **kwargs)
                self.assertEqual(mock.calls[-1]["operation_id"], op_id)
                if operation.response == "empty":
                    self.assertIsNone(result)
                elif operation.response == "stream":
                    self.assertIsInstance(result, hadronbox.StreamResponse)
                    with result:
                        self.assertEqual(result.status, 200)
                        self.assertIn(b"event:", result.read())
                elif operation.response == "binary":
                    self.assertEqual(result, b"\x00\x01\xff")
                else:
                    self.assertTrue(hasattr(result, "to_dict"), f"{op_id} returns a generated model")
                    self.assertIsNotNone(getattr(result, "data", None))


if __name__ == "__main__":
    unittest.main()
