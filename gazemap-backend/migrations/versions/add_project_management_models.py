"""Add project management models

Revision ID: add_proj_mgmt
Revises: 28f2a32d8dab
Create Date: 2025-10-21 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'add_proj_mgmt'
down_revision: Union[str, Sequence[str], None] = '28f2a32d8dab'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Add version_id column to heatmap_results
    op.add_column('heatmap_results', sa.Column('version_id', sa.String(length=36), nullable=True))
    op.create_index(op.f('ix_heatmap_results_version_id'), 'heatmap_results', ['version_id'], unique=False)

    # Create projects table
    op.create_table('projects',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('owner_id', sa.String(length=36), nullable=False),
        sa.Column('is_public', sa.Boolean(), nullable=True),
        sa.Column('settings', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['owner_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_projects_owner_id'), 'projects', ['owner_id'], unique=False)

    # Create design_versions table
    op.create_table('design_versions',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('project_id', sa.String(length=36), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('image_url', sa.String(length=512), nullable=False),
        sa.Column('thumbnail_url', sa.String(length=512), nullable=True),
        sa.Column('analysis_id', sa.String(length=36), nullable=True),
        sa.Column('created_by', sa.String(length=36), nullable=False),
        sa.Column('parent_version_id', sa.String(length=36), nullable=True),
        sa.Column('branch_name', sa.String(length=50), nullable=True),
        sa.Column('tags', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ),
        sa.ForeignKeyConstraint(['created_by'], ['users.id'], ),
        sa.ForeignKeyConstraint(['analysis_id'], ['heatmap_results.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_design_versions_project_id'), 'design_versions', ['project_id'], unique=False)
    op.create_index(op.f('ix_design_versions_created_by'), 'design_versions', ['created_by'], unique=False)
    op.create_index(op.f('ix_design_versions_analysis_id'), 'design_versions', ['analysis_id'], unique=False)

    # Add foreign key constraint for heatmap_results.version_id
    op.create_foreign_key('fk_heatmap_results_version_id', 'heatmap_results', 'design_versions', ['version_id'], ['id'])


def downgrade() -> None:
    """Downgrade schema."""
    # Remove foreign key constraint
    op.drop_constraint('fk_heatmap_results_version_id', 'heatmap_results', type_='foreignkey')

    # Drop design_versions table
    op.drop_index(op.f('ix_design_versions_analysis_id'), table_name='design_versions')
    op.drop_index(op.f('ix_design_versions_created_by'), table_name='design_versions')
    op.drop_index(op.f('ix_design_versions_project_id'), table_name='design_versions')
    op.drop_table('design_versions')

    # Drop projects table
    op.drop_index(op.f('ix_projects_owner_id'), table_name='projects')
    op.drop_table('projects')

    # Remove version_id column from heatmap_results
    op.drop_index(op.f('ix_heatmap_results_version_id'), table_name='heatmap_results')
    op.drop_column('heatmap_results', 'version_id')