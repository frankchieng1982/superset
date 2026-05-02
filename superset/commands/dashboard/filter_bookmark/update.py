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
    DashboardFilterBookmarkForbiddenError,
    DashboardFilterBookmarkNotFoundError,
    DashboardFilterBookmarkUpdateFailedError,
)
from superset.daos.dashboard import DashboardDAO
from superset.daos.dashboard_filter_bookmark import DashboardFilterBookmarkDAO
from superset.models.dashboard_filter_bookmark import DashboardFilterBookmark
from superset.utils.core import get_user_id
from superset.utils.decorators import on_error, transaction


class UpdateDashboardFilterBookmarkCommand(BaseCommand):
    def __init__(
        self,
        dashboard_id: int | str,
        bookmark_id: int,
        data: dict[str, Any],
    ):
        self._dashboard_id = dashboard_id
        self._bookmark_id = bookmark_id
        self._data = data
        self._bookmark: DashboardFilterBookmark | None = None

    @transaction(
        on_error=partial(
            on_error, reraise=DashboardFilterBookmarkUpdateFailedError
        )
    )
    def run(self) -> DashboardFilterBookmark:
        self.validate()
        return self._update_bookmark()

    def validate(self) -> None:
        user_id = get_user_id()
        if user_id is None:
            raise DashboardFilterBookmarkForbiddenError()

        dashboard_id_int: int
        if isinstance(self._dashboard_id, str):
            dashboard = DashboardDAO.get_by_id_or_slug(self._dashboard_id)
            dashboard_id_int = dashboard.id
        else:
            dashboard_id_int = self._dashboard_id

        self._bookmark = DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user(
            bookmark_id=self._bookmark_id,
            dashboard_id=dashboard_id_int,
            user_id=user_id,
        )

        if not self._bookmark:
            raise DashboardFilterBookmarkNotFoundError(
                bookmark_id=str(self._bookmark_id)
            )

        name = self._data.get("name")
        if name is not None:
            name = name.strip()
            if not name:
                raise ValidationError(
                    [_("Bookmark name cannot be empty")], field_name="name"
                )

            existing = DashboardFilterBookmarkDAO.find_one_or_none(
                dashboard_id=dashboard_id_int,
                user_id=user_id,
                name=name,
            )
            if existing and existing.id != self._bookmark_id:
                raise ValidationError(
                    [_("Bookmark name already exists")], field_name="name"
                )

    def _update_bookmark(self) -> DashboardFilterBookmark:
        if not self._bookmark:
            raise DashboardFilterBookmarkNotFoundError()

        attributes: dict[str, Any] = {}

        if "name" in self._data:
            attributes["name"] = self._data["name"].strip()
        if "description" in self._data:
            attributes["description"] = self._data["description"]
        if "filter_state" in self._data:
            attributes["filter_state"] = self._data["filter_state"]
        if "data_mask" in self._data:
            attributes["data_mask"] = self._data["data_mask"]
        if "url_params" in self._data:
            attributes["url_params"] = self._data["url_params"]

        return DashboardFilterBookmarkDAO.update(self._bookmark, attributes)
