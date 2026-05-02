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
import { makeApi } from '@superset-ui/core';
import {
  getFilterBookmarks,
  getFilterBookmark,
  createFilterBookmark,
  updateFilterBookmark,
  deleteFilterBookmark,
} from './keyValue';

jest.mock('@superset-ui/core', () => ({
  ...jest.requireActual('@superset-ui/core'),
  makeApi: jest.fn(),
}));

const mockedMakeApi = makeApi as jest.Mock;

describe('FilterBookmark API functions', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('getFilterBookmarks should call makeApi with correct config', () => {
    const mockApiFn = jest.fn().mockResolvedValue({ result: [] });
    mockedMakeApi.mockReturnValue(mockApiFn);

    getFilterBookmarks(1);

    expect(mockedMakeApi).toHaveBeenCalledWith({
      method: 'GET',
      endpoint: '/api/v1/dashboard/1/filter_bookmarks/',
    });
    expect(mockApiFn).toHaveBeenCalled();
  });

  test('getFilterBookmark should call makeApi with correct config', () => {
    const mockApiFn = jest.fn().mockResolvedValue({ result: {} });
    mockedMakeApi.mockReturnValue(mockApiFn);

    getFilterBookmark(1, 100);

    expect(mockedMakeApi).toHaveBeenCalledWith({
      method: 'GET',
      endpoint: '/api/v1/dashboard/1/filter_bookmarks/100/',
    });
    expect(mockApiFn).toHaveBeenCalled();
  });

  test('createFilterBookmark should call makeApi with correct config', () => {
    const mockApiFn = jest.fn().mockResolvedValue({ result: {} });
    mockedMakeApi.mockReturnValue(mockApiFn);

    const data = {
      name: 'Test Bookmark',
      description: 'Test description',
      filter_state: { key: 'value' },
      data_mask: { filter1: { value: 'test' } },
      url_params: { param1: 'value1' },
    };

    createFilterBookmark(1, data);

    expect(mockedMakeApi).toHaveBeenCalledWith({
      method: 'POST',
      endpoint: '/api/v1/dashboard/1/filter_bookmarks/',
    });
    expect(mockApiFn).toHaveBeenCalledWith(data);
  });

  test('updateFilterBookmark should call makeApi with correct config', () => {
    const mockApiFn = jest.fn().mockResolvedValue({ result: {} });
    mockedMakeApi.mockReturnValue(mockApiFn);

    const data = {
      name: 'Updated Bookmark',
      description: 'Updated description',
    };

    updateFilterBookmark(1, 100, data);

    expect(mockedMakeApi).toHaveBeenCalledWith({
      method: 'PUT',
      endpoint: '/api/v1/dashboard/1/filter_bookmarks/100/',
    });
    expect(mockApiFn).toHaveBeenCalledWith(data);
  });

  test('deleteFilterBookmark should call makeApi with correct config', () => {
    const mockApiFn = jest.fn().mockResolvedValue({});
    mockedMakeApi.mockReturnValue(mockApiFn);

    deleteFilterBookmark(1, 100);

    expect(mockedMakeApi).toHaveBeenCalledWith({
      method: 'DELETE',
      endpoint: '/api/v1/dashboard/1/filter_bookmarks/100/',
    });
    expect(mockApiFn).toHaveBeenCalled();
  });

  test('getFilterBookmarks should return the result from API', async () => {
    const mockBookmarks = [
      { id: 1, name: 'Bookmark 1' },
      { id: 2, name: 'Bookmark 2' },
    ];
    const mockApiFn = jest.fn().mockResolvedValue({ result: mockBookmarks });
    mockedMakeApi.mockReturnValue(mockApiFn);

    const result = await getFilterBookmarks(1);

    expect(result).toEqual(mockBookmarks);
  });

  test('getFilterBookmark should return the result from API', async () => {
    const mockBookmark = { id: 1, name: 'Test Bookmark' };
    const mockApiFn = jest.fn().mockResolvedValue({ result: mockBookmark });
    mockedMakeApi.mockReturnValue(mockApiFn);

    const result = await getFilterBookmark(1, 100);

    expect(result).toEqual(mockBookmark);
  });
});
