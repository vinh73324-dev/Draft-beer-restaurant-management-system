"""Independent full product baseline. Do not run on shared/V6 schema."""

from alembic import op
from app.domain.models import Base, MutationLock

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    Base.metadata.create_all(op.get_bind())
    op.bulk_insert(MutationLock.__table__, [{"id": 1}])


def downgrade():
    raise RuntimeError(
        "Downgrade deliberately disabled: export/review data before removing baseline."
    )
