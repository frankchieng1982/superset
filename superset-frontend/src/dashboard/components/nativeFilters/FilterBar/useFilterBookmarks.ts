/**
 * Licensed to the Apache Software Foundation (ASF) under one
 * or more contributor license agreements.  See the NOTICE file
 * distributed with this work for additional information
 * regarding copyright ownership.  The ASF licenses this file
 * to you under the Apache License, Version 2.0 (the
 * "License"); you may not use this file except in compliance
 * with the License.  You may obtain a copy of the License at
 *
 *   http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing,
 * software distributed under the License is distributed on an
 * "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
 * KIND, either express or implied.  See the License for the
 * specific language governing permissions and limitations
 * under the License.
 */
import { useState, useCallback, useEffect } from 'react';
import {
  getFilterBookmarks,
  createFilterBookmark,
  updateFilterBookmark,
  deleteFilterBookmark,
} from '../keyValue';
import {
  DashboardFilterBookmark,
  DashboardFilterBookmarkCreate,
  DashboardFilterBookmarkUpdate,
} from 'src/dashboard/types';

export function useFilterBookmarks(dashboardId: number | null) {
  const [bookmarks, setBookmarks] = useState<DashboardFilterBookmark[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const fetchBookmarks = useCallback(async () => {
    if (!dashboardId) return;

    setLoading(true);
    setError(null);

    try {
      const result = await getFilterBookmarks(dashboardId);
      setBookmarks(result);
    } catch (err) {
      setError(err as Error);
    } finally {
      setLoading(false);
    }
  }, [dashboardId]);

  const createBookmark = useCallback(
    async (data: DashboardFilterBookmarkCreate) => {
      if (!dashboardId) throw new Error('Dashboard ID is required');

      const result = await createFilterBookmark(dashboardId, data);
      setBookmarks(prev => [...prev, result]);
      return result;
    },
    [dashboardId],
  );

  const updateBookmark = useCallback(
    async (bookmarkId: number, data: DashboardFilterBookmarkUpdate) => {
      if (!dashboardId) throw new Error('Dashboard ID is required');

      const result = await updateFilterBookmark(dashboardId, bookmarkId, data);
      setBookmarks(prev =>
        prev.map(bookmark =>
          bookmark.id === bookmarkId ? result : bookmark,
        ),
      );
      return result;
    },
    [dashboardId],
  );

  const deleteBookmark = useCallback(
    async (bookmarkId: number) => {
      if (!dashboardId) throw new Error('Dashboard ID is required');

      await deleteFilterBookmark(dashboardId, bookmarkId);
      setBookmarks(prev => prev.filter(bookmark => bookmark.id !== bookmarkId));
    },
    [dashboardId],
  );

  useEffect(() => {
    fetchBookmarks();
  }, [fetchBookmarks]);

  return {
    bookmarks,
    loading,
    error,
    refresh: fetchBookmarks,
    createBookmark,
    updateBookmark,
    deleteBookmark,
  };
}
