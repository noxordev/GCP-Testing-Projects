import argparse
import re
import sys
from typing import Optional, Sequence

from google.api_core import exceptions as api_exceptions
from google.cloud import iam_admin_v1

ROLE_ID_PATTERN = re.compile(r"[a-zA-Z0-9_.]{3,64}")

DEFAULT_ROLE_ID = "vm_starter_stopper"
DEFAULT_TITLE = "VM Starter Stopper"
DEFAULT_DESCRIPTION = (
    "Custom role allowing only starting and stopping Compute Engine instances."
)
DEFAULT_PERMISSIONS = (
    "compute.instances.start",
    "compute.instances.stop",
)


def validate_project_id(project_id: str) -> str:
    """Validate that a GCP project ID is non-empty at the CLI/input boundary."""
    cleaned = project_id.strip()
    if not cleaned:
        raise ValueError("project_id cannot be empty.")
    return cleaned


def validate_role_id(role_id: str) -> str:
    """Validate GCP custom role ID rules (3-64 chars: letters, digits, '_' or '.')."""
    if not ROLE_ID_PATTERN.fullmatch(role_id):
        raise ValueError(
            "Invalid role_id. Use 3-64 characters with letters, numbers, underscores (_), or dots (.) — hyphens (-) are not allowed."
        )
    return role_id


def build_create_role_request(
    project_id: str,
    role_id: str,
    title: str = DEFAULT_TITLE,
    description: str = DEFAULT_DESCRIPTION,
    permissions: Sequence[str] = DEFAULT_PERMISSIONS,
) -> iam_admin_v1.CreateRoleRequest:
    """Build a CreateRoleRequest without performing any network I/O."""
    valid_project_id = validate_project_id(project_id)
    valid_role_id = validate_role_id(role_id)
    permission_list = list(permissions)
    if not permission_list:
        raise ValueError("permissions cannot be empty.")

    role = iam_admin_v1.Role(
        title=title,
        description=description,
        included_permissions=permission_list,
        stage=iam_admin_v1.Role.RoleLaunchStage.GA,
    )
    return iam_admin_v1.CreateRoleRequest(
        parent=f"projects/{valid_project_id}",
        role_id=valid_role_id,
        role=role,
    )


def create_role(
    project_id: str,
    role_id: str,
    title: str = DEFAULT_TITLE,
    description: str = DEFAULT_DESCRIPTION,
    permissions: Sequence[str] = DEFAULT_PERMISSIONS,
    client: Optional[iam_admin_v1.IAMClient] = None,
) -> str:
    """Create a project-level custom IAM role in GCP and return its resource name."""
    request = build_create_role_request(
        project_id=project_id,
        role_id=role_id,
        title=title,
        description=description,
        permissions=permissions,
    )
    iam_client = client if client is not None else iam_admin_v1.IAMClient()
    response = iam_client.create_role(request=request)
    return response.name


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    """Parse CLI arguments for creating the custom IAM role."""
    parser = argparse.ArgumentParser(
        description="Create a custom GCP IAM role to start and stop Compute Engine instances."
    )
    parser.add_argument(
        "--project-id",
        required=True,
        help="Target GCP Project ID (e.g. project-4e240f09-8cc7-448b-98a).",
    )
    parser.add_argument(
        "--role-id",
        default=DEFAULT_ROLE_ID,
        help=f"Custom role ID using letters, numbers, '_' or '.' (no hyphens). Default: {DEFAULT_ROLE_ID}.",
    )
    parser.add_argument(
        "--title",
        default=DEFAULT_TITLE,
        help=f"Human-readable role title in the GCP Console. Default: {DEFAULT_TITLE}.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point returning explicit exit codes."""
    args = parse_args(argv)
    try:
        role_name = create_role(
            project_id=args.project_id,
            role_id=args.role_id,
            title=args.title,
        )
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 2
    except api_exceptions.AlreadyExists:
        print(
            f"Role 'projects/{args.project_id}/roles/{args.role_id}' already exists (or was deleted within the last 7 days).",
            file=sys.stderr,
        )
        return 1
    except api_exceptions.GoogleAPICallError as err:
        print(f"GCP API error: {err}", file=sys.stderr)
        return 1

    print(f"Rol creado: {role_name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
