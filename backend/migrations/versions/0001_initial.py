"""Initial Tasks schema for new databases; stamp existing databases only after review."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mssql

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('Tasks',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('title', sa.Unicode(200), nullable=False),
        sa.Column('description', sa.UnicodeText(), nullable=True),
        sa.Column('status', sa.Unicode(20), nullable=False, server_default=sa.text("'pending'")),
        sa.Column('created_at', mssql.DATETIME2(), nullable=False, server_default=sa.text('SYSUTCDATETIME()')),
        sa.Column('updated_at', mssql.DATETIME2(), nullable=False, server_default=sa.text('SYSUTCDATETIME()')),
        sa.CheckConstraint("status IN ('pending', 'in_progress', 'completed')", name='CK_Tasks_Status'), schema='dbo')

def downgrade():
    op.drop_table('Tasks', schema='dbo')
