import argparse
import re
import sys

from google.api_core import exceptions as api_exceptions
from google.cloud import iam_admin_v1

ROLE_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_.]{3,64}$")
DEFAULT_PERMISSIONS = [
    "compute.instances.start",
    "compute.instances.stop",
]


def create_role(
    project_id: str,
    role_id: str,
    title: str = "VM Starter Stopper",
    description: str = "Custom role allowing only starting and stopping Compute Engine instances.",
) -> str:
    """Create a project-level custom IAM role to start and stop Compute VMs."""
    if not ROLE_ID_PATTERN.match(role_id):
        raise ValueError(
            "Invalid role_id. Use 3-64 characters with letters, numbers, underscores (_), or dots (.) — hyphens (-) are not allowed."
        )

    client = iam_admin_v1.IAMClient()
    parent = f"projects/{project_id}"
    role = iam_admin_v1.Role(
        title=title,
        description=description,
        included_permissions=DEFAULT_PERMISSIONS,
        stage=iam_admin_v1.Role.RoleLaunchStage.GA,
    )
    request = iam_admin_v1.CreateRoleRequest(
        parent=parent,
        role_id=role_id,
        role=role,
    )

    response = client.create_role(request=request)
    return response.name


def parse_args() -> argparse.Namespace:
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
        default="vm_starter_stopper",
        help="Custom role ID using letters, numbers, '_' or '.' (no hyphens). Default: vm_starter_stopper.",
    )
    parser.add_argument(
        "--title",
        default="VM Starter Stopper",
        help="Human-readable role title in the GCP Console.",
    )
    return parser.parse_args()


def main() -> int:
    """CLI entry point."""
    args = parse_args()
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
