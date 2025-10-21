"""add_collaboration_models

Revision ID: bdb1a865c398
Revises: add_proj_mgmt
Create Date: 2025-10-21 18:41:37.237910

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bdb1a865c398'
down_revision: Union[str, Sequence[str], None] = 'add_proj_mgmt'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Create collaboration_sessions table
    op.create_table('collaboration_sessions',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('project_id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('socket_id', sa.String(36), nullable=False),
        sa.Column('joined_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('last_activity', sa.DateTime(timezone=True), server_default=sa.text('now()'), onupdate=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('idx_collaboration_sessions_project_id', 'project_id'),
        sa.Index('idx_collaboration_sessions_user_id', 'user_id'),
        sa.Index('idx_collaboration_sessions_socket_id', 'socket_id')
    )

    # Create comments table
    op.create_table('comments',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('project_id', sa.String(36), nullable=False),
        sa.Column('version_id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('parent_comment_id', sa.String(36), nullable=True),
        sa.Column('text', sa.Text(), nullable=False),
        sa.Column('x_position', sa.Float(), nullable=False),
        sa.Column('y_position', sa.Float(), nullable=False),
        sa.Column('is_resolved', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), onupdate=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['parent_comment_id'], ['comments.id'], ),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.ForeignKeyConstraint(['version_id'], ['design_versions.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('idx_comments_project_id', 'project_id'),
        sa.Index('idx_comments_version_id', 'version_id'),
        sa.Index('idx_comments_user_id', 'user_id'),
        sa.Index('idx_comments_parent_comment_id', 'parent_comment_id')
    )

    # Create user_presence table
    op.create_table('user_presence',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('project_id', sa.String(36), nullable=False),
        sa.Column('socket_id', sa.String(36), nullable=False),
        sa.Column('cursor_x', sa.Float(), nullable=True),
        sa.Column('cursor_y', sa.Float(), nullable=True),
        sa.Column('is_online', sa.Boolean(), nullable=True),
        sa.Column('last_seen', sa.DateTime(timezone=True), server_default=sa.text('now()'), onupdate=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('idx_user_presence_user_id', 'user_id'),
        sa.Index('idx_user_presence_project_id', 'project_id'),
        sa.Index('idx_user_presence_socket_id', 'socket_id')
    )


def downgrade() -> None:
    """Downgrade schema."""
    # Drop tables in reverse order (due to foreign key constraints)
    op.drop_table('user_presence')
    op.drop_table('comments')
    op.drop_table('collaboration_sessions')
