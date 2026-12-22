"""add destinataire creator

Revision ID: 82693dff9142
Revises: 4fd4ef663a06
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "82693dff9142"
down_revision: Union[str, Sequence[str], None] = "4fd4ef663a06"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "destinataires",
        sa.Column("id_client_createur", sa.Integer(), nullable=True),
    )
    op.create_index(
        "ix_destinataires_id_client_createur",
        "destinataires",
        ["id_client_createur"],
        unique=False,
    )
    op.create_foreign_key(
        "destinataires_id_client_createur_fkey",
        "destinataires",
        "clients_expediteurs",
        ["id_client_createur"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "destinataires_id_client_createur_fkey",
        "destinataires",
        type_="foreignkey",
    )
    op.drop_index(
        "ix_destinataires_id_client_createur",
        table_name="destinataires",
    )
    op.drop_column("destinataires", "id_client_createur")
