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
from __future__ import annotations

from typing import Any

from superset.daos.base import BaseDAO
from superset.extensions import db
from superset.models.dashboard_filter_bookmark import DashboardFilterBookmark
from superset.utils.core import get_user_id


class DashboardFilterBookmarkDAO(BaseDAO[DashboardFilterBookmark]):
    @classmethod
    def find_by_dashboard_and_user(
        cls,
        dashboard_id: int,
        user_id: int | None = None,
    ) -> list[DashboardFilterBookmark]:
        if user_id is None:
            user_id = get_user_id()
        if user_id is None:
            return []
        query = db.session.query(DashboardFilterBookmark).filter(
            DashboardFilterBookmark.dashboard_id == dashboard_id,
            DashboardFilterBookmark.user_id == user_id,
        )
        return query.order_by(DashboardFilterBookmark.changed_on.desc()).all()

    @classmethod
    def find_by_id_dashboard_and_user(
        cls,
        bookmark_id: int,
        dashboard_id: int,
        user_id: int | None = None,
    ) -> DashboardFilterBookmark | None:
        if user_id is None:
            user_id = get_user_id()
        if user_id is None:
            return None
        return (
            db.session.query(DashboardFilterBookmark)
            .filter(
                DashboardFilterBookmark.id == bookmark_id,
                DashboardFilterBookmark.dashboard_id == dashboard_id,
                DashboardFilterBookmark.user_id == user_id,
            )
            .one_or_none()
        )

    @classmethod
    def find_by_uuid_dashboard_and_user(
        cls,
        bookmark_uuid: str,
        dashboard_id: int,
        user_id: int | None = None,
    ) -> DashboardFilterBookmark | None:
        if user_id is None:
            user_id = get_user_id()
        if user_id is None:
            return None
        return (
            db.session.query(DashboardFilterBookmark)
            .filter(
                DashboardFilterBookmark.uuid == bookmark_uuid,
                DashboardFilterBookmark.dashboard_id == dashboard_id,
                DashboardFilterBookmark.user_id == user_id,
            )
            .one_or_none()
        )

    @classmethod
    def create(
        cls,
        item: DashboardFilterBookmark | None = None,
        attributes: dict[str, Any] | None = None,
    ) -> DashboardFilterBookmark:
        if not item:
            item = DashboardFilterBookmark()
        if attributes:
            for key, value in attributes.items():
                if key in ["filter_state", "data_mask", "url_params"]:
                    setattr(item, key, value)
                else:
                    setattr(item, key, value)
        db.session.add(item)
        return item

    @classmethod
    def update(
        cls,
        item: DashboardFilterBookmark | None = None,
        attributes: dict[str, Any] | None = None,
    ) -> DashboardFilterBookmark:
        if not item:
            item = DashboardFilterBookmark()
        if attributes:
            for key, value in attributes.items():
                if key in ["filter_state", "data_mask", "url_params"]:
                    setattr(item, key, value)
                else:
                    setattr(item, key, value)
        if item not in db.session:
            return db.session.merge(item)
        return item
