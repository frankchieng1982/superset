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

from functools import partial
from typing import Any

from flask_babel import lazy_gettext as _
from marshmallow import ValidationError

from superset.commands.base import BaseCommand
from superset.commands.dashboard.exceptions import (
    DashboardFilterBookmarkCreateFailedError,
    DashboardFilterBookmarkInvalidError,
    DashboardForbiddenError,
)
from superset.daos.dashboard import DashboardDAO
from superset.daos.dashboard_filter_bookmark import DashboardFilterBookmarkDAO
from superset.models.dashboard_filter_bookmark import DashboardFilterBookmark
from superset.utils.core import get_user_id
from superset.utils.decorators import on_error, transaction


class CreateDashboardFilterBookmarkCommand(BaseCommand):
    def __init__(
        self,
        dashboard_id: int | str,
        data: dict[str, Any],
    ):
        self._dashboard_id = dashboard_id
        self._data = data
        self._bookmark: DashboardFilterBookmark | None = None

    @transaction(
        on_error=partial(
            on_error, reraise=DashboardFilterBookmarkCreateFailedError
        )
    )
    def run(self) -> DashboardFilterBookmark:
        self.validate()
        return self._create_bookmark()

    def validate(self) -> None:
        dashboard = DashboardDAO.get_by_id_or_slug(self._dashboard_id)
        if not dashboard:
            raise DashboardFilterBookmarkInvalidError(
                _("Dashboard not found or access denied")
            )

        user_id = get_user_id()
        if user_id is None:
            raise DashboardForbiddenError()

        name = self._data.get("name", "")
        if not name or not name.strip():
            raise ValidationError(
                [_("Bookmark name is required")], field_name="name"
            )

        existing = DashboardFilterBookmarkDAO.find_one_or_none(
            dashboard_id=dashboard.id,
            user_id=user_id,
            name=name.strip(),
        )
        if existing:
            raise ValidationError(
                [_("Bookmark name already exists")], field_name="name"
            )

    def _create_bookmark(self) -> DashboardFilterBookmark:
        user_id = get_user_id()
        dashboard = DashboardDAO.get_by_id_or_slug(self._dashboard_id)

        attributes: dict[str, Any] = {
            "dashboard_id": dashboard.id,
            "user_id": user_id,
            "name": self._data["name"].strip(),
            "description": self._data.get("description"),
            "filter_state": self._data.get("filter_state", {}),
            "data_mask": self._data.get("data_mask"),
            "url_params": self._data.get("url_params"),
        }

        self._bookmark = DashboardFilterBookmarkDAO.create(attributes=attributes)
        return self._bookmark
