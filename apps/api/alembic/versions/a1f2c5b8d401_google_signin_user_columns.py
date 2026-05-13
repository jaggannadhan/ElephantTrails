"""google sign-in: nullable password_hash, add google_sub

Revision ID: a1f2c5b8d401
Revises: 997816225913
Create Date: 2026-05-06 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a1f2c5b8d401"
down_revision: Union[str, Sequence[str], None] = "997816225913"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("users", "password_hash", existing_type=sa.String(), nullable=True)
    op.add_column("users", sa.Column("google_sub", sa.String(), nullable=True))
    op.create_index(
        op.f("ix_users_google_sub"), "users", ["google_sub"], unique=True
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_users_google_sub"), table_name="users")
    op.drop_column("users", "google_sub")
    # Note: this will fail if any user row has password_hash IS NULL
    # (Google-only accounts). Backfill or drop those rows before downgrading.
    op.alter_column("users", "password_hash", existing_type=sa.String(), nullable=False)
