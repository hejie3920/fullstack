"""${message}

迁移 ID: ${up_revision}
父迁移: ${down_revision | comma,n}
创建时间: ${create_date}

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# 迁移版本标识
revision: str = ${repr(up_revision)}
down_revision: Union[str, None] = ${repr(down_revision)}
branch_labels: Union[str, Sequence[str], None] = ${repr(branch_labels)}
depends_on: Union[str, Sequence[str], None] = ${repr(depends_on)}


def upgrade() -> None:
    """升级：应用此迁移的变更"""
    ${upgrades if upgrades else "pass"}


def downgrade() -> None:
    """降级：回滚此迁移的变更"""
    ${downgrades if downgrades else "pass"}
