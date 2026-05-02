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

from superset.commands.base import BaseCommand
from superset.commands.dashboard.exceptions import (
    DashboardFilterBookmarkForbiddenError,
    DashboardFilterBookmarkNotFoundError,
)
from superset.daos.dashboard import DashboardDAO
from superset.daos.dashboard_filter_bookmark import DashboardFilterBookmarkDAO
from superset.models.dashboard_filter_bookmark import DashboardFilterBookmark
from superset.utils.core import get_user_id


class GetDashboardFilterBookmarksCommand(BaseCommand):
    def __init__(
        self,
        dashboard_id: int | str,
        bookmark_id: int | None = None,
    ):
        self._dashboard_id = dashboard_id
        self._bookmark_id = bookmark_id
        self._bookmarks: (
            list[DashboardFilterBookmark] | DashboardFilterBookmark | None
        ) = None

    def run(self) -> list[DashboardFilterBookmark] | DashboardFilterBookmark | None:
        self.validate()
        return self._bookmarks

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

        if self._bookmark_id is not None:
            self._bookmarks = (
                DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user(
                    bookmark_id=self._bookmark_id,
                    dashboard_id=dashboard_id_int,
                    user_id=user_id,
                )
            )
            if not self._bookmarks:
                raise DashboardFilterBookmarkNotFoundError(
                    bookmark_id=str(self._bookmark_id)
                )
        else:
            self._bookmarks = DashboardFilterBookmarkDAO.find_by_dashboard_and_user(
                dashboard_id=dashboard_id_int,
                user_id=user_id,
            )
