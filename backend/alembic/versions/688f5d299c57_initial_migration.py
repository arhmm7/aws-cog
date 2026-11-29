"""Create missing base tables and require a Cognito subject.

Revision ID: 688f5d299c57
Revises: 
Create Date: 2026-11-23 14:30:32.021250

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '688f5d299c57'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Historically the API created these tables at startup. Compose runs
    # migrations before the API, so a fresh database needs the base schema
    # created here. Keep this idempotent for databases whose tables already
    # exist outside Alembic's version history.
    tables = set(sa.inspect(op.get_bind()).get_table_names())

    if "users" not in tables:
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("sub_id", sa.String(), nullable=True),
            sa.Column("username", sa.String(), nullable=True),
            sa.Column("email_address", sa.String(), nullable=True),
            sa.Column("name", sa.String(), nullable=True),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("sub_id"),
            sa.UniqueConstraint("username"),
            sa.UniqueConstraint("email_address"),
        )
        tables.add("users")

    if "organizations" not in tables:
        op.create_table(
            "organizations",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("name", sa.String(), nullable=False),
            sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("name"),
        )
        tables.add("organizations")

    if "projects" not in tables:
        op.create_table(
            "projects",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("title", sa.String(), nullable=False),
            sa.Column("description", sa.String(), nullable=False),
            sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
            sa.Column("organization_id", sa.Integer(), nullable=False),
            sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
            sa.PrimaryKeyConstraint("id"),
        )
        tables.add("projects")

    if "organization_memberships" not in tables:
        op.create_table(
            "organization_memberships",
            sa.Column("user_id", sa.Integer(), nullable=False),
            sa.Column("organization_id", sa.Integer(), nullable=False),
            sa.Column("role", sa.String(length=32), nullable=False),
            sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
            sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"]),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
            sa.PrimaryKeyConstraint("user_id", "organization_id"),
        )
        tables.add("organization_memberships")

    if "project_memberships" not in tables:
        op.create_table(
            "project_memberships",
            sa.Column("user_id", sa.Integer(), nullable=False),
            sa.Column("project_id", sa.Integer(), nullable=False),
            sa.Column("role", sa.String(length=32), nullable=False),
            sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
            sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
            sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
            sa.PrimaryKeyConstraint("user_id", "project_id"),
        )
        tables.add("project_memberships")

    if "assets" not in tables:
        op.create_table(
            "assets",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("title", sa.String(), nullable=False),
            sa.Column("description", sa.String(), nullable=False),
            sa.Column("capture_date", sa.Date(), nullable=True),
            sa.Column("object_key", sa.String(), nullable=False),
            sa.Column("project_id", sa.Integer(), nullable=False),
            sa.ForeignKeyConstraint(["project_id"], ["projects.id"]),
            sa.PrimaryKeyConstraint("id"),
        )

    op.alter_column('users', 'sub_id',
               existing_type=sa.VARCHAR(),
               nullable=False)


def downgrade() -> None:
    op.alter_column('users', 'sub_id',
               existing_type=sa.VARCHAR(),
               nullable=True)
