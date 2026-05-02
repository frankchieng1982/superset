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

import uuid
from typing import Any

from flask_appbuilder import Model
from sqlalchemy import Column, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy_utils import UUIDType

from superset.models.helpers import AuditMixinNullable
from superset.utils import json


class DashboardFilterBookmark(Model, AuditMixinNullable):
    """
    A bookmark for saving and restoring dashboard filter states.

    Users can save their current filter state (native filters, time range,
    URL parameters) as a personal bookmark and restore it later with one click.
    Bookmarks are personal (only visible to the creator) and respect
    dashboard permissions.
    """

    __tablename__ = "dashboard_filter_bookmarks"
    __table_args__ = (UniqueConstraint("dashboard_id", "user_id", "name"),)

    id = Column(Integer, primary_key=True)
    uuid = Column(
        UUIDType(binary=True), default=uuid.uuid4, unique=True, nullable=False
    )

    dashboard_id = Column(
        Integer,
        ForeignKey("dashboards.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    dashboard = relationship(
        "Dashboard",
        foreign_keys=[dashboard_id],
    )

    user_id = Column(
        Integer,
        ForeignKey("ab_user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    _filter_state = Column("filter_state", Text, nullable=False)
    _data_mask = Column("data_mask", Text, nullable=True)
    _url_params = Column("url_params", Text, nullable=True)

    @property
    def filter_state(self) -> dict[str, Any]:
        return json.loads(self._filter_state) if self._filter_state else {}

    @filter_state.setter
    def filter_state(self, value: dict[str, Any]) -> None:
        self._filter_state = json.dumps(value)

    @property
    def data_mask(self) -> dict[str, Any] | None:
        return json.loads(self._data_mask) if self._data_mask else None

    @data_mask.setter
    def data_mask(self, value: dict[str, Any] | None) -> None:
        self._data_mask = json.dumps(value) if value is not None else None

    @property
    def url_params(self) -> list[tuple[str, str]] | None:
        return json.loads(self._url_params) if self._url_params else None

    @url_params.setter
    def url_params(self, value: list[tuple[str, str]] | None) -> None:
        self._url_params = json.dumps(value) if value is not None else None
