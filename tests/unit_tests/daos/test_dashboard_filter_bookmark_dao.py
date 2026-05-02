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

from unittest.mock import MagicMock, patch

from superset.daos.dashboard_filter_bookmark import DashboardFilterBookmarkDAO
from superset.models.dashboard_filter_bookmark import DashboardFilterBookmark


class TestDashboardFilterBookmarkDAO:
    """Test DashboardFilterBookmarkDAO functionality"""

    @patch("superset.daos.dashboard_filter_bookmark.db.session")
    def test_find_by_dashboard_and_user(self, mock_session):
        """Test finding bookmarks by dashboard_id and user_id"""
        mock_bookmark1 = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark1.id = 1
        mock_bookmark1.name = "Test Bookmark 1"

        mock_bookmark2 = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark2.id = 2
        mock_bookmark2.name = "Test Bookmark 2"

        mock_query = MagicMock()
        mock_session.query.return_value = mock_query
        mock_filter = MagicMock()
        mock_query.filter.return_value = mock_filter
        mock_order_by = MagicMock()
        mock_filter.order_by.return_value = mock_order_by
        mock_order_by.all.return_value = [mock_bookmark1, mock_bookmark2]

        result = DashboardFilterBookmarkDAO.find_by_dashboard_and_user(
            dashboard_id=1, user_id=1
        )

        assert len(result) == 2
        assert result[0].name == "Test Bookmark 1"
        assert result[1].name == "Test Bookmark 2"

    @patch("superset.daos.dashboard_filter_bookmark.db.session")
    def test_find_by_dashboard_and_user_empty(self, mock_session):
        """Test finding bookmarks when none exist"""
        mock_query = MagicMock()
        mock_session.query.return_value = mock_query
        mock_filter = MagicMock()
        mock_query.filter.return_value = mock_filter
        mock_order_by = MagicMock()
        mock_filter.order_by.return_value = mock_order_by
        mock_order_by.all.return_value = []

        result = DashboardFilterBookmarkDAO.find_by_dashboard_and_user(
            dashboard_id=1, user_id=1
        )

        assert result == []

    @patch("superset.daos.dashboard_filter_bookmark.db.session")
    def test_find_by_id_dashboard_and_user(self, mock_session):
        """Test finding a single bookmark by id, dashboard_id, and user_id"""
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1
        mock_bookmark.name = "Test Bookmark"

        mock_query = MagicMock()
        mock_session.query.return_value = mock_query
        mock_filter = MagicMock()
        mock_query.filter.return_value = mock_filter
        mock_filter.one_or_none.return_value = mock_bookmark

        result = DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user(
            bookmark_id=1, dashboard_id=1, user_id=1
        )

        assert result == mock_bookmark
        assert result.name == "Test Bookmark"

    @patch("superset.daos.dashboard_filter_bookmark.db.session")
    def test_find_by_id_dashboard_and_user_not_found(self, mock_session):
        """Test finding a bookmark that doesn't exist"""
        mock_query = MagicMock()
        mock_session.query.return_value = mock_query
        mock_filter = MagicMock()
        mock_query.filter.return_value = mock_filter
        mock_filter.one_or_none.return_value = None

        result = DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user(
            bookmark_id=999, dashboard_id=1, user_id=1
        )

        assert result is None
