"""Allow the full unsigned 32-bit NumPy seed range in experiment records."""
import sqlalchemy as sa
from alembic import op

revision = "0002a"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column("run", "seed", schema="exp", type_=sa.BigInteger())


def downgrade():
    # PostgreSQL rejects the cast if any recorded seed exceeds INT_MAX.
    op.alter_column("run", "seed", schema="exp", type_=sa.Integer())
