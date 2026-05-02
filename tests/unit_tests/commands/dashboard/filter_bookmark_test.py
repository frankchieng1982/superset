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

import pytest
from marshmallow import ValidationError
from pytest_mock import MockerFixture

from superset.commands.dashboard.filter_bookmark.create import (
    CreateDashboardFilterBookmarkCommand,
)
from superset.commands.dashboard.filter_bookmark.delete import (
    DeleteDashboardFilterBookmarkCommand,
)
from superset.commands.dashboard.exceptions import (
    DashboardFilterBookmarkCreateFailedError,
    DashboardFilterBookmarkDeleteFailedError,
    DashboardFilterBookmarkForbiddenError,
    DashboardFilterBookmarkNotFoundError,
    DashboardFilterBookmarkUpdateFailedError,
)
from superset.commands.dashboard.filter_bookmark.get import (
    GetDashboardFilterBookmarksCommand,
)
from superset.commands.dashboard.filter_bookmark.update import (
    UpdateDashboardFilterBookmarkCommand,
)
from superset.daos.dashboard_filter_bookmark import DashboardFilterBookmarkDAO
from superset.models.dashboard_filter_bookmark import DashboardFilterBookmark


class TestCreateDashboardFilterBookmarkCommand:
    """Test CreateDashboardFilterBookmarkCommand"""

    def test_validate_valid_data(self, mocker: MockerFixture):
        """Test validate with valid data"""
        mock_dashboard = MagicMock()
        mock_dashboard.id = 1

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardDAO.get_by_id_or_slug",
            return_value=mock_dashboard,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardFilterBookmarkDAO.find_one_or_none",
            return_value=None,
        )

        command = CreateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            data={"name": "Test Bookmark", "filter_state": {"key": "value"}},
        )

        command.validate()

        assert command._data["name"] == "Test Bookmark"
        assert command._data["filter_state"] == {"key": "value"}

    def test_validate_missing_name(self, mocker: MockerFixture):
        """Test validate with missing name"""
        mock_dashboard = MagicMock()
        mock_dashboard.id = 1

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardDAO.get_by_id_or_slug",
            return_value=mock_dashboard,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.get_user_id",
            return_value=1,
        )

        command = CreateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            data={"filter_state": {"key": "value"}},
        )

        with pytest.raises(ValidationError):
            command.validate()

    def test_validate_empty_name(self, mocker: MockerFixture):
        """Test validate with empty name"""
        mock_dashboard = MagicMock()
        mock_dashboard.id = 1

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardDAO.get_by_id_or_slug",
            return_value=mock_dashboard,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.get_user_id",
            return_value=1,
        )

        command = CreateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            data={"name": "   ", "filter_state": {"key": "value"}},
        )

        with pytest.raises(ValidationError):
            command.validate()

    def test_validate_duplicate_name(self, mocker: MockerFixture):
        """Test validate with duplicate name"""
        mock_dashboard = MagicMock()
        mock_dashboard.id = 1
        mock_existing = MagicMock(spec=DashboardFilterBookmark)
        mock_existing.id = 1

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardDAO.get_by_id_or_slug",
            return_value=mock_dashboard,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardFilterBookmarkDAO.find_one_or_none",
            return_value=mock_existing,
        )

        command = CreateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            data={"name": "Existing Bookmark", "filter_state": {"key": "value"}},
        )

        with pytest.raises(ValidationError):
            command.validate()

    def test_validate_user_not_logged_in(self, mocker: MockerFixture):
        """Test validate when user is not logged in"""
        mock_dashboard = MagicMock()
        mock_dashboard.id = 1

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardDAO.get_by_id_or_slug",
            return_value=mock_dashboard,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.get_user_id",
            return_value=None,
        )

        command = CreateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            data={"name": "Test Bookmark", "filter_state": {"key": "value"}},
        )

        with pytest.raises(DashboardFilterBookmarkForbiddenError):
            command.validate()

    def test_validate_dashboard_not_found(self, mocker: MockerFixture):
        """Test validate when dashboard is not found"""
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardDAO.get_by_id_or_slug",
            return_value=None,
        )

        command = CreateDashboardFilterBookmarkCommand(
            dashboard_id=999,
            data={"name": "Test Bookmark", "filter_state": {"key": "value"}},
        )

        with pytest.raises(Exception):
            command.validate()

    @patch("superset.commands.dashboard.filter_bookmark.create.db")
    def test_run_success(self, mock_db, mocker: MockerFixture):
        """Test run with success"""
        mock_dashboard = MagicMock()
        mock_dashboard.id = 1
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1
        mock_bookmark.name = "Test Bookmark"

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardDAO.get_by_id_or_slug",
            return_value=mock_dashboard,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardFilterBookmarkDAO.find_one_or_none",
            return_value=None,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardFilterBookmarkDAO.create",
            return_value=mock_bookmark,
        )

        command = CreateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            data={"name": "Test Bookmark", "filter_state": {"key": "value"}},
        )

        result = command.run()

        assert result == mock_bookmark
        mock_db.session.commit.assert_called_once()

    @patch("superset.commands.dashboard.filter_bookmark.create.db")
    def test_run_failure(self, mock_db, mocker: MockerFixture):
        """Test run with failure"""
        mock_dashboard = MagicMock()
        mock_dashboard.id = 1

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardDAO.get_by_id_or_slug",
            return_value=mock_dashboard,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardFilterBookmarkDAO.find_one_or_none",
            return_value=None,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.create.DashboardFilterBookmarkDAO.create",
            side_effect=Exception("DB Error"),
        )

        command = CreateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            data={"name": "Test Bookmark", "filter_state": {"key": "value"}},
        )

        with pytest.raises(DashboardFilterBookmarkCreateFailedError):
            command.run()

        mock_db.session.rollback.assert_called_once()


class TestUpdateDashboardFilterBookmarkCommand:
    """Test UpdateDashboardFilterBookmarkCommand"""

    def test_validate_bookmark_found(self, mocker: MockerFixture):
        """Test validate when bookmark is found"""
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1
        mock_bookmark.name = "Old Name"

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=mock_bookmark,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_one_or_none",
            return_value=None,
        )

        command = UpdateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=1,
            data={"name": "New Name"},
        )

        command.validate()

        assert command._bookmark == mock_bookmark

    def test_validate_bookmark_not_found(self, mocker: MockerFixture):
        """Test validate when bookmark is not found"""
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=None,
        )

        command = UpdateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=999,
            data={"name": "New Name"},
        )

        with pytest.raises(DashboardFilterBookmarkNotFoundError):
            command.validate()

    def test_validate_user_not_logged_in(self, mocker: MockerFixture):
        """Test validate when user is not logged in"""
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.get_user_id",
            return_value=None,
        )

        command = UpdateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=1,
            data={"name": "New Name"},
        )

        with pytest.raises(DashboardFilterBookmarkForbiddenError):
            command.validate()

    def test_validate_duplicate_name(self, mocker: MockerFixture):
        """Test validate with duplicate name (different bookmark)"""
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1
        mock_bookmark.name = "Old Name"

        mock_existing = MagicMock(spec=DashboardFilterBookmark)
        mock_existing.id = 2
        mock_existing.name = "New Name"

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=mock_bookmark,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_one_or_none",
            return_value=mock_existing,
        )

        command = UpdateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=1,
            data={"name": "New Name"},
        )

        with pytest.raises(ValidationError):
            command.validate()

    def test_validate_same_name_allowed(self, mocker: MockerFixture):
        """Test validate with same name (same bookmark) is allowed"""
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1
        mock_bookmark.name = "Same Name"

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=mock_bookmark,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_one_or_none",
            return_value=mock_bookmark,
        )

        command = UpdateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=1,
            data={"name": "Same Name"},
        )

        command.validate()

        assert command._bookmark == mock_bookmark

    @patch("superset.commands.dashboard.filter_bookmark.update.db")
    def test_run_success(self, mock_db, mocker: MockerFixture):
        """Test run with success"""
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1
        mock_bookmark.name = "Old Name"

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=mock_bookmark,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_one_or_none",
            return_value=None,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.update",
            return_value=mock_bookmark,
        )

        command = UpdateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=1,
            data={"name": "New Name"},
        )

        result = command.run()

        assert result == mock_bookmark
        mock_db.session.commit.assert_called_once()

    @patch("superset.commands.dashboard.filter_bookmark.update.db")
    def test_run_failure(self, mock_db, mocker: MockerFixture):
        """Test run with failure"""
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=mock_bookmark,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.find_one_or_none",
            return_value=None,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.update.DashboardFilterBookmarkDAO.update",
            side_effect=Exception("DB Error"),
        )

        command = UpdateDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=1,
            data={"name": "New Name"},
        )

        with pytest.raises(DashboardFilterBookmarkUpdateFailedError):
            command.run()

        mock_db.session.rollback.assert_called_once()


class TestDeleteDashboardFilterBookmarkCommand:
    """Test DeleteDashboardFilterBookmarkCommand"""

    def test_validate_bookmark_found(self, mocker: MockerFixture):
        """Test validate when bookmark is found"""
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=mock_bookmark,
        )

        command = DeleteDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=1,
        )

        command.validate()

        assert command._bookmark == mock_bookmark

    def test_validate_bookmark_not_found(self, mocker: MockerFixture):
        """Test validate when bookmark is not found"""
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=None,
        )

        command = DeleteDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=999,
        )

        with pytest.raises(DashboardFilterBookmarkNotFoundError):
            command.validate()

    def test_validate_user_not_logged_in(self, mocker: MockerFixture):
        """Test validate when user is not logged in"""
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.get_user_id",
            return_value=None,
        )

        command = DeleteDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=1,
        )

        with pytest.raises(DashboardFilterBookmarkForbiddenError):
            command.validate()

    @patch("superset.commands.dashboard.filter_bookmark.delete.db")
    def test_run_success(self, mock_db, mocker: MockerFixture):
        """Test run with success"""
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=mock_bookmark,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.DashboardFilterBookmarkDAO.delete",
        )

        command = DeleteDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=1,
        )

        command.run()

        DashboardFilterBookmarkDAO.delete.assert_called_once_with(model=mock_bookmark)
        mock_db.session.commit.assert_called_once()

    @patch("superset.commands.dashboard.filter_bookmark.delete.db")
    def test_run_failure(self, mock_db, mocker: MockerFixture):
        """Test run with failure"""
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=mock_bookmark,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.delete.DashboardFilterBookmarkDAO.delete",
            side_effect=Exception("DB Error"),
        )

        command = DeleteDashboardFilterBookmarkCommand(
            dashboard_id=1,
            bookmark_id=1,
        )

        with pytest.raises(DashboardFilterBookmarkDeleteFailedError):
            command.run()

        mock_db.session.rollback.assert_called_once()


class TestGetDashboardFilterBookmarksCommand:
    """Test GetDashboardFilterBookmarksCommand"""

    def test_run_list_success(self, mocker: MockerFixture):
        """Test run for list with success"""
        mock_bookmark1 = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark1.id = 1
        mock_bookmark1.name = "Bookmark 1"

        mock_bookmark2 = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark2.id = 2
        mock_bookmark2.name = "Bookmark 2"

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.get.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.get.DashboardFilterBookmarkDAO.find_by_dashboard_and_user",
            return_value=[mock_bookmark1, mock_bookmark2],
        )

        command = GetDashboardFilterBookmarksCommand(
            dashboard_id=1,
        )

        result = command.run()

        assert len(result) == 2
        assert result[0].name == "Bookmark 1"
        assert result[1].name == "Bookmark 2"

    def test_run_get_single_success(self, mocker: MockerFixture):
        """Test run for single bookmark with success"""
        mock_bookmark = MagicMock(spec=DashboardFilterBookmark)
        mock_bookmark.id = 1
        mock_bookmark.name = "Test Bookmark"

        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.get.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.get.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=mock_bookmark,
        )

        command = GetDashboardFilterBookmarksCommand(
            dashboard_id=1,
            bookmark_id=1,
        )

        result = command.run()

        assert result == mock_bookmark
        assert result.name == "Test Bookmark"

    def test_run_get_single_not_found(self, mocker: MockerFixture):
        """Test run for single bookmark when not found"""
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.get.get_user_id",
            return_value=1,
        )
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.get.DashboardFilterBookmarkDAO.find_by_id_dashboard_and_user",
            return_value=None,
        )

        command = GetDashboardFilterBookmarksCommand(
            dashboard_id=1,
            bookmark_id=999,
        )

        with pytest.raises(DashboardFilterBookmarkNotFoundError):
            command.run()

    def test_run_user_not_logged_in(self, mocker: MockerFixture):
        """Test run when user is not logged in"""
        mocker.patch(
            "superset.commands.dashboard.filter_bookmark.get.get_user_id",
            return_value=None,
        )

        command = GetDashboardFilterBookmarksCommand(
            dashboard_id=1,
        )

        with pytest.raises(DashboardFilterBookmarkForbiddenError):
            command.run()
