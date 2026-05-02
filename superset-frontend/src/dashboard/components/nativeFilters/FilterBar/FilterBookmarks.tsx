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
import { useState, useCallback, useMemo } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { t } from '@apache-superset/core/translation';
import { css, styled, useTheme } from '@apache-superset/core/theme';
import {
  Button,
  Dropdown,
  MenuProps,
  Tooltip,
  Space,
  Popconfirm,
  Loading,
  Icons,
} from '@superset-ui/core/components';
import { DataMaskStateWithId, FilterState } from '@superset-ui/core';
import { SaveBookmarkModal } from './SaveBookmarkModal';
import { useFilterBookmarks } from './useFilterBookmarks';
import {
  DashboardFilterBookmark,
  DashboardFilterBookmarkCreate,
  DashboardFilterBookmarkUpdate,
  RootState,
} from 'src/dashboard/types';
import { updateDataMask } from 'src/dataMask/actions';
import { URL_PARAMS } from 'src/constants';
import { getDashboardUrlParams } from 'src/utils/urlUtils';
import { useHistory } from 'react-router-dom';
import { isEmpty } from 'lodash';

const StyledButton = styled(Button)`
  padding: 0;
`;

const BookmarkItem = styled.div<{ isFirst: boolean; isLast: boolean }>`
  ${({ theme, isFirst, isLast }) => css`
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: ${theme.sizeUnit * 2}px ${theme.sizeUnit * 3}px;
    cursor: pointer;
    border-radius: ${theme.borderRadius}px;

    &:hover {
      background-color: ${theme.colors.grayscale.light4};
    }

    ${isFirst &&
    css`
      margin-top: 4px;
    `}

    ${isLast &&
    css`
      margin-bottom: 4px;
    `}
  `}
`;

const BookmarkInfo = styled.div`
  display: flex;
  flex-direction: column;
  min-width: 0;
  flex: 1;
`;

const BookmarkName = styled.div`
  ${({ theme }) => css`
    font-weight: ${theme.fontWeights.normal};
    color: ${theme.colors.grayscale.dark1};
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  `}
`;

const BookmarkDescription = styled.div`
  ${({ theme }) => css`
    font-size: ${theme.typography.sizes.s}px;
    color: ${theme.colors.grayscale.light1};
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-top: 2px;
  `}
`;

const BookmarkActions = styled.div`
  display: flex;
  align-items: center;
  margin-left: 8px;
  opacity: 0;
  transition: opacity 0.2s;

  ${BookmarkItem}:hover & {
    opacity: 1;
  }
`;

const EmptyState = styled.div`
  ${({ theme }) => css`
    padding: ${theme.sizeUnit * 4}px;
    text-align: center;
    color: ${theme.colors.grayscale.light1};
  `}
`;

const LoadingContainer = styled.div`
  display: flex;
  justify-content: center;
  padding: 24px;
`;

export interface FilterBookmarksProps {
  dashboardId: number;
  onApplyBookmark?: (bookmark: DashboardFilterBookmark) => void;
}

export function FilterBookmarks({
  dashboardId,
  onApplyBookmark,
}: FilterBookmarksProps) {
  const theme = useTheme();
  const dispatch = useDispatch();
  const history = useHistory();

  const { bookmarks, loading, createBookmark, updateBookmark, deleteBookmark } =
    useFilterBookmarks(dashboardId);

  const [showSaveModal, setShowSaveModal] = useState(false);
  const [bookmarkToEdit, setBookmarkToEdit] = useState<DashboardFilterBookmark | null>(
    null,
  );
  const [dropdownVisible, setDropdownVisible] = useState(false);

  const dataMaskApplied: DataMaskStateWithId = useSelector<RootState, DataMaskStateWithId>(
    state => state.dataMask,
  );

  const nativeFiltersState = useSelector<RootState, { filters: Record<string, { filterState?: FilterState }> }>(
    state => state.nativeFilters,
  );

  const getCurrentFilterState = useCallback(() => {
    const filterState: Record<string, any> = {};
    const urlParams = getDashboardUrlParams([
      URL_PARAMS.nativeFilters.name,
      URL_PARAMS.nativeFiltersKey.name,
      URL_PARAMS.permalinkKey.name,
    ]);

    Object.entries(nativeFiltersState.filters || {}).forEach(([key, filter]) => {
      if (filter.filterState) {
        filterState[key] = filter.filterState;
      }
    });

    return {
      filterState,
      dataMask: dataMaskApplied,
      urlParams: isEmpty(urlParams) ? undefined : urlParams,
    };
  }, [nativeFiltersState.filters, dataMaskApplied]);

  const applyBookmark = useCallback(
    (bookmark: DashboardFilterBookmark) => {
      if (bookmark.dataMask) {
        Object.entries(bookmark.dataMask).forEach(([filterId, dataMask]) => {
          dispatch(updateDataMask(filterId, dataMask));
        });
      }

      if (bookmark.urlParams && bookmark.urlParams.length > 0) {
        const { search, pathname } = history.location;
        const currentParams = new URLSearchParams(search);
        const newParams = new URLSearchParams();

        currentParams.forEach((value, key) => {
          newParams.append(key, value);
        });

        bookmark.urlParams.forEach(([key, value]) => {
          newParams.set(key, value);
        });

        history.replace({
          pathname,
          search: newParams.toString(),
        });
      }

      if (onApplyBookmark) {
        onApplyBookmark(bookmark);
      }

      setDropdownVisible(false);
    },
    [dispatch, history, onApplyBookmark],
  );

  const handleSaveBookmark = useCallback(
    async (data: DashboardFilterBookmarkCreate) => {
      const currentState = getCurrentFilterState();
      const saveData: DashboardFilterBookmarkCreate = {
        ...data,
        filterState: currentState.filterState,
        dataMask: currentState.dataMask,
        urlParams: currentState.urlParams,
      };

      if (bookmarkToEdit) {
        const updateData: DashboardFilterBookmarkUpdate = {
          name: saveData.name,
          description: saveData.description,
          filterState: saveData.filterState,
          dataMask: saveData.dataMask,
          urlParams: saveData.urlParams,
        };
        return updateBookmark(bookmarkToEdit.id, updateData);
      }
      return createBookmark(saveData);
    },
    [getCurrentFilterState, bookmarkToEdit, createBookmark, updateBookmark],
  );

  const handleEditBookmark = useCallback(
    (bookmark: DashboardFilterBookmark, e: React.MouseEvent) => {
      e.stopPropagation();
      setBookmarkToEdit(bookmark);
      setShowSaveModal(true);
      setDropdownVisible(false);
    },
    [],
  );

  const handleDeleteBookmark = useCallback(
    async (bookmark: DashboardFilterBookmark, e: React.MouseEvent) => {
      e.stopPropagation();
      try {
        await deleteBookmark(bookmark.id);
      } catch (error) {
        console.error('Failed to delete bookmark:', error);
      }
    },
    [deleteBookmark],
  );

  const handleNewBookmark = useCallback(() => {
    setBookmarkToEdit(null);
    setShowSaveModal(true);
    setDropdownVisible(false);
  }, []);

  const dropdownRender = useCallback(() => {
    if (loading) {
      return (
        <LoadingContainer>
          <Loading />
        </LoadingContainer>
      );
    }

    if (bookmarks.length === 0) {
      return (
        <div style={{ minWidth: 200 }}>
          <div
            onClick={handleNewBookmark}
            css={css`
              padding: 8px 12px;
              cursor: pointer;

              &:hover {
                background-color: ${theme.colors.grayscale.light4};
              }
            `}
          >
            <Space>
              <Icons.PlusOutlined />
              {t('Save current filters')}
            </Space>
          </div>
          <div
            css={css`
              height: 1px;
              background-color: ${theme.colors.grayscale.light3};
              margin: 4px 0;
            `}
          />
          <EmptyState>
            <Icons.BookOutlined
              iconSize="xl"
              css={css`
                opacity: 0.5;
                margin-bottom: 8px;
              `}
            />
            <div>{t('No saved filter bookmarks')}</div>
          </EmptyState>
        </div>
      );
    }

    return (
      <div style={{ minWidth: 280, maxHeight: 400, overflowY: 'auto' }}>
        <div
          onClick={handleNewBookmark}
          css={css`
            padding: 8px 12px;
            cursor: pointer;

            &:hover {
              background-color: ${theme.colors.grayscale.light4};
            }
          `}
        >
          <Space>
            <Icons.PlusOutlined />
            {t('Save current filters')}
          </Space>
        </div>
        <div
          css={css`
            height: 1px;
            background-color: ${theme.colors.grayscale.light3};
            margin: 4px 0;
          `}
        />
        {bookmarks.map((bookmark, index) => (
          <BookmarkItem
            key={bookmark.id}
            isFirst={index === 0}
            isLast={index === bookmarks.length - 1}
            onClick={() => applyBookmark(bookmark)}
          >
            <BookmarkInfo>
              <BookmarkName>{bookmark.name}</BookmarkName>
              {bookmark.description && (
                <BookmarkDescription>{bookmark.description}</BookmarkDescription>
              )}
            </BookmarkInfo>
            <BookmarkActions onClick={e => e.stopPropagation()}>
              <Tooltip title={t('Edit bookmark')}>
                <Button
                  type="text"
                  icon={<Icons.EditOutlined />}
                  size="small"
                  onClick={e => handleEditBookmark(bookmark, e)}
                />
              </Tooltip>
              <Popconfirm
                title={t('Are you sure you want to delete this bookmark?')}
                onConfirm={e => handleDeleteBookmark(bookmark, e as unknown as React.MouseEvent)}
                okText={t('Delete')}
                cancelText={t('Cancel')}
              >
                <Tooltip title={t('Delete bookmark')}>
                  <Button
                    type="text"
                    danger
                    icon={<Icons.DeleteOutlined />}
                    size="small"
                  />
                </Tooltip>
              </Popconfirm>
            </BookmarkActions>
          </BookmarkItem>
        ))}
      </div>
    );
  }, [loading, bookmarks, handleNewBookmark, applyBookmark, handleEditBookmark, handleDeleteBookmark, theme]);

  return (
    <>
      <Dropdown
        dropdownRender={dropdownRender}
        trigger={['click']}
        open={dropdownVisible}
        onOpenChange={setDropdownVisible}
      >
        <StyledButton buttonStyle="link">
          <Space>
            <Icons.BookOutlined iconSize="l" />
            <span
              css={css`
                font-weight: ${theme.fontWeights.normal};
              `}
            >
              {t('Bookmarks')}
            </span>
          </Space>
        </StyledButton>
      </Dropdown>
      <SaveBookmarkModal
        show={showSaveModal}
        onHide={() => {
          setShowSaveModal(false);
          setBookmarkToEdit(null);
        }}
        onSave={handleSaveBookmark}
        existingBookmarks={bookmarks}
        bookmarkToEdit={bookmarkToEdit}
      />
    </>
  );
}
