"""create infrastructure objects

Revision ID: 000000000002
Revises: 
Create Date: 2025-12-06 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geometry

# revision identifiers, used by Alembic.
revision = '000000000002'
down_revision = None
branch_labels = None
depends_on = None

from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geometry

def upgrade() -> None:
    # включаем расширение postgis
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    op.create_table(
        "infrastructure_objects",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("category", sa.String(length=50), nullable=False),
        sa.Column("subtype", sa.String(length=100), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("source", sa.String(length=50), nullable=False, server_default="excel"),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="approved"),
        sa.Column(
            "location",
            Geometry(geometry_type="POINT", srid=4326),
            nullable=False,
        ),
    )
    op.create_index("ix_infrastructure_objects_category", "infrastructure_objects", ["category"])
    op.create_index("ix_infrastructure_objects_id", "infrastructure_objects", ["id"])

def upgrade() -> None:
    op.create_table(
        'infrastructure_objects',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('subtype', sa.String(length=100), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('source', sa.String(length=50), nullable=False, server_default=sa.text("'excel'")),
        sa.Column('status', sa.String(length=20), nullable=False, server_default=sa.text("'approved'")),
        sa.Column('location', Geometry(geometry_type='POINT', srid=4326), nullable=False),
    )
    # optional index for category (model had index=True)
    op.create_index('ix_infrastructure_objects_category', 'infrastructure_objects', ['category'])


def downgrade() -> None:
    op.drop_index('ix_infrastructure_objects_category', table_name='infrastructure_objects')
    op.drop_table('infrastructure_objects')
