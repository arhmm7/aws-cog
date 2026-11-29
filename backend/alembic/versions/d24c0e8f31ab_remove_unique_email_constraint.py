"""Remove email uniqueness; Cognito subject is the account identity.

Revision ID: d24c0e8f31ab
Revises: 9b82d73a2ce1
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d24c0e8f31ab"
down_revision: Union[str, Sequence[str], None] = "9b82d73a2ce1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    constraints = sa.inspect(op.get_bind()).get_unique_constraints("users")
    email_constraint = next(
        (
            constraint
            for constraint in constraints
            if constraint.get("column_names") == ["email_address"]
        ),
        None,
    )
    if email_constraint is None:
        return

    name = email_constraint.get("name")
    if name:
        op.drop_constraint(name, "users", type_="unique")
    else:
        # SQLite reflects unnamed UNIQUE constraints; name the reflected
        # constraint so batch mode can rebuild the table without this one.
        with op.batch_alter_table(
            "users",
            naming_convention={"uq": "uq_%(table_name)s_%(column_0_name)s"},
        ) as batch_op:
            batch_op.drop_constraint("uq_users_email_address", type_="unique")


def downgrade() -> None:
    with op.batch_alter_table(
        "users",
        naming_convention={"uq": "uq_%(table_name)s_%(column_0_name)s"},
    ) as batch_op:
        batch_op.create_unique_constraint("uq_users_email_address", ["email_address"])
