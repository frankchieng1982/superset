# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
"""Create dashboard_filter_bookmarks table

Revision ID: 1a2b3c4d5e6f
Revises: 4b2a8c9d3e1f
Create Date: 2026-04-30 12:00:00.000000

"""

from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy_utils import UUIDType

from superset.migrations.shared.utils import (
    create_fks_for_table,
    create_index,
    create_table,
    drop_fks_for_table,
    drop_index,
    drop_table,
)

# revision identifiers, used by Alembic.
revision = "1a2b3c4d5e6f"
down_revision = "4b2a8c9d3e1f"

TABLE_NAME = "dashboard_filter_bookmarks"


def upgrade():
    """
    Create dashboard_filter_bookmarks table for storing user-specific filter bookmarks.

    This table allows users to save:
    - native filters configuration
    - time range (via data_mask)
    - URL parameters

    Bookmarks are:
    - User-specific (only visible to the creator)
    - Dashboard-scoped
    - Protected by unique constraint on (dashboard_id, user_id, name)
    """
    create_table(
        TABLE_NAME,
        Column("id", Integer, primary_key=True),
        Column("uuid", UUIDType(binary=True), nullable=False, unique=True),
        Column("dashboard_id", Integer, nullable=False),
        Column("user_id", Integer, nullable=False),
        Column("name", String(255), nullable=False),
        Column("description", Text, nullable=True),
        Column("filter_state", Text, nullable=False),
        Column("data_mask", Text, nullable=True),
        Column("url_params", Text, nullable=True),
        Column("created_on", DateTime, nullable=True),
        Column("changed_on", DateTime, nullable=True),
        Column("created_by_fk", Integer, nullable=True),
        Column("changed_by_fk", Integer, nullable=True),
        UniqueConstraint(
            "dashboard_id", "user_id", "name", name="uq_dashboard_filter_bookmarks_dashboard_user_name"
        ),
    )

    create_index(TABLE_NAME, "ix_dashboard_filter_bookmarks_dashboard_id", ["dashboard_id"])
    create_index(TABLE_NAME, "ix_dashboard_filter_bookmarks_user_id", ["user_id"])
    create_index(TABLE_NAME, "ix_dashboard_filter_bookmarks_uuid", ["uuid"], unique=True)

    create_fks_for_table(
        foreign_key_name="fk_dashboard_filter_bookmarks_dashboard_id_dashboards",
        table_name=TABLE_NAME,
        referenced_table="dashboards",
        local_cols=["dashboard_id"],
        remote_cols=["id"],
        ondelete="CASCADE",
    )

    create_fks_for_table(
        foreign_key_name="fk_dashboard_filter_bookmarks_user_id_ab_user",
        table_name=TABLE_NAME,
        referenced_table="ab_user",
        local_cols=["user_id"],
        remote_cols=["id"],
        ondelete="CASCADE",
    )

    create_fks_for_table(
        foreign_key_name="fk_dashboard_filter_bookmarks_created_by_fk_ab_user",
        table_name=TABLE_NAME,
        referenced_table="ab_user",
        local_cols=["created_by_fk"],
        remote_cols=["id"],
        ondelete="SET NULL",
    )

    create_fks_for_table(
        foreign_key_name="fk_dashboard_filter_bookmarks_changed_by_fk_ab_user",
        table_name=TABLE_NAME,
        referenced_table="ab_user",
        local_cols=["changed_by_fk"],
        remote_cols=["id"],
        ondelete="SET NULL",
    )


def downgrade():
    """
    Drop dashboard_filter_bookmarks table and all related indexes and foreign keys.
    """
    drop_fks_for_table(
        TABLE_NAME,
        [
            "fk_dashboard_filter_bookmarks_dashboard_id_dashboards",
            "fk_dashboard_filter_bookmarks_user_id_ab_user",
            "fk_dashboard_filter_bookmarks_created_by_fk_ab_user",
            "fk_dashboard_filter_bookmarks_changed_by_fk_ab_user",
        ],
    )

    drop_index(TABLE_NAME, "ix_dashboard_filter_bookmarks_dashboard_id")
    drop_index(TABLE_NAME, "ix_dashboard_filter_bookmarks_user_id")
    drop_index(TABLE_NAME, "ix_dashboard_filter_bookmarks_uuid")

    drop_table(TABLE_NAME)
