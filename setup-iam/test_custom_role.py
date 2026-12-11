import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

from google.api_core import exceptions as api_exceptions
from google.cloud import iam_admin_v1

import custom_role


class FakeIAMClient:
    """In-memory stub for IAMClient to test create_role without touching GCP."""

    def __init__(self, error: Exception | None = None) -> None:
        self.requests: list[iam_admin_v1.CreateRoleRequest] = []
        self.error = error

    def create_role(self, request: iam_admin_v1.CreateRoleRequest) -> SimpleNamespace:
        self.requests.append(request)
        if self.error is not None:
            raise self.error
        return SimpleNamespace(name=f"{request.parent}/roles/{request.role_id}")


class TestCustomRole(unittest.TestCase):
    def test_validate_role_id_accepts_valid_values(self) -> None:
        self.assertEqual(custom_role.validate_role_id("vm_starter_stopper"), "vm_starter_stopper")
        self.assertEqual(custom_role.validate_role_id("role.v1_2"), "role.v1_2")

    def test_validate_role_id_rejects_hyphens_spaces_short_and_newlines(self) -> None:
        invalid_ids = [
            "vm-starter-stopper",
            "ab",
            "vm starter",
            "vm_starter\n",
            "a" * 65,
        ]
        for bad_id in invalid_ids:
            with self.subTest(bad_id=bad_id):
                with self.assertRaises(ValueError):
                    custom_role.validate_role_id(bad_id)

    def test_defaults_are_immutable_and_shared(self) -> None:
        args = custom_role.parse_args(["--project-id", "my-project"])
        self.assertIsInstance(custom_role.DEFAULT_PERMISSIONS, tuple)
        self.assertEqual(args.role_id, custom_role.DEFAULT_ROLE_ID)
        self.assertEqual(args.title, custom_role.DEFAULT_TITLE)

    def test_build_create_role_request_builds_expected_payload(self) -> None:
        request = custom_role.build_create_role_request(
            project_id="my-project",
            role_id="vm_starter_stopper",
        )
        self.assertEqual(request.parent, "projects/my-project")
        self.assertEqual(request.role_id, "vm_starter_stopper")
        self.assertEqual(request.role.title, custom_role.DEFAULT_TITLE)
        self.assertEqual(request.role.description, custom_role.DEFAULT_DESCRIPTION)
        self.assertEqual(
            list(request.role.included_permissions),
            list(custom_role.DEFAULT_PERMISSIONS),
        )
        self.assertEqual(request.role.stage, iam_admin_v1.Role.RoleLaunchStage.GA)

    def test_build_create_role_request_rejects_empty_project_or_permissions(self) -> None:
        with self.assertRaises(ValueError):
            custom_role.build_create_role_request(project_id="   ", role_id="vm_starter")
        with self.assertRaises(ValueError):
            custom_role.build_create_role_request(
                project_id="my-project",
                role_id="vm_starter",
                permissions=(),
            )

    def test_create_role_calls_client_without_touching_gcp(self) -> None:
        fake_client = FakeIAMClient()
        role_name = custom_role.create_role(
            project_id="my-project",
            role_id="vm_starter_stopper",
            client=fake_client,  # type: ignore[arg-type]
        )
        self.assertEqual(role_name, "projects/my-project/roles/vm_starter_stopper")
        self.assertEqual(len(fake_client.requests), 1)
        self.assertEqual(fake_client.requests[0].role_id, "vm_starter_stopper")

    def test_main_returns_2_on_invalid_role_id_before_creating_client(self) -> None:
        stderr = io.StringIO()
        with patch.object(custom_role.iam_admin_v1, "IAMClient") as client_cls:
            with redirect_stderr(stderr):
                exit_code = custom_role.main(
                    ["--project-id", "my-project", "--role-id", "invalid-hyphen"]
                )
        self.assertEqual(exit_code, 2)
        self.assertIn("Error:", stderr.getvalue())
        client_cls.assert_not_called()

    def test_main_returns_1_when_role_already_exists(self) -> None:
        fake_client = FakeIAMClient(error=api_exceptions.AlreadyExists("already exists"))
        stderr = io.StringIO()
        with patch.object(custom_role.iam_admin_v1, "IAMClient", return_value=fake_client):
            with redirect_stderr(stderr):
                exit_code = custom_role.main(["--project-id", "my-project"])
        self.assertEqual(exit_code, 1)
        self.assertIn("already exists", stderr.getvalue())

    def test_main_returns_0_and_prints_created_role_on_success(self) -> None:
        fake_client = FakeIAMClient()
        stdout = io.StringIO()
        with patch.object(custom_role.iam_admin_v1, "IAMClient", return_value=fake_client):
            with redirect_stdout(stdout):
                exit_code = custom_role.main(["--project-id", "my-project"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            stdout.getvalue().strip(),
            "Rol creado: projects/my-project/roles/vm_starter_stopper",
        )


if __name__ == "__main__":
    unittest.main()
