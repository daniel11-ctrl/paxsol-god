"""Add ML metadata columns to signals table

Revision ID: 20241112_add_signal_ml_columns
Revises:
Create Date: 2025-11-12
"""

from alembic import op
import sqlalchemy as sa  # type: ignore

# revision identifiers, used by Alembic.
revision = "20241112_add_signal_ml_columns"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("signals") as batch_op:
        batch_op.add_column(sa.Column("win_probability", sa.Numeric(5, 4)))
        batch_op.add_column(sa.Column("features", sa.JSON(), nullable=True))
        batch_op.add_column(sa.Column("model_metadata", sa.JSON(), nullable=True))
        batch_op.add_column(sa.Column("profit_ratio", sa.Numeric(10, 4)))
        batch_op.add_column(sa.Column("kelly_fraction", sa.Numeric(6, 4)))


def downgrade():
    with op.batch_alter_table("signals") as batch_op:
        batch_op.drop_column("kelly_fraction")
        batch_op.drop_column("profit_ratio")
        batch_op.drop_column("model_metadata")
        batch_op.drop_column("features")
        batch_op.drop_column("win_probability")

