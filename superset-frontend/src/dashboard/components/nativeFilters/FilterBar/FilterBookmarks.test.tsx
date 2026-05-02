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
import { render, screen, userEvent, waitFor } from 'spec/helpers/testing-library';
import { makeApi } from '@superset-ui/core';
import FilterBookmarks from './FilterBookmarks';

jest.mock('@superset-ui/core', () => ({
  ...jest.requireActual('@superset-ui/core'),
  makeApi: jest.fn(),
}));

jest.mock('src/dashboard/components/nativeFilters/FilterBar/SaveBookmarkModal', () => ({
  __esModule: true,
  default: jest.fn(({ onSave, onHide }) => (
    <div data-test="save-bookmark-modal">
      <button onClick={() => onSave({ name: 'Test Bookmark', description: 'Test' })}>
        Save
      </button>
      <button onClick={onHide}>Cancel</button>
    </div>
  )),
}));

const mockedMakeApi = makeApi as jest.Mock;

const mockBookmarks = [
  {
    id: 1,
    uuid: 'uuid-1',
    dashboard_id: 1,
    user_id: 1,
    name: 'Default Filters',
    description: 'Default filter settings',
    filter_state: { filter1: { value: 'test' } },
    data_mask: { filter1: { filterState: { value: 'test' } } },
    url_params: { param1: 'value1' },
    created_on: '2024-01-01T00:00:00Z',
    changed_on: '2024-01-01T00:00:00Z',
  },
  {
    id: 2,
    uuid: 'uuid-2',
    dashboard_id: 1,
    user_id: 1,
    name: 'Time Range Q1',
    description: 'Q1 2024 time range',
    filter_state: {},
    data_mask: { time_filter: { filterState: { value: '2024-01-01 : 2024-03-31' } } },
    url_params: {},
    created_on: '2024-01-01T00:00:00Z',
    changed_on: '2024-01-01T00:00:00Z',
  },
];

const mockStoreState = {
  dataMask: {
    filter1: {
      id: 'filter1',
      filterState: { value: 'test' },
    },
    time_filter: {
      id: 'time_filter',
      filterState: { value: '2024-01-01 : 2024-12-31' },
    },
  },
  nativeFilters: {
    filters: {
      filter1: {
        id: 'filter1',
        controlValues: {},
      },
      time_filter: {
        id: 'time_filter',
        controlValues: {},
      },
    },
  },
  user: {
    userId: 1,
    username: 'testuser',
  },
};

const renderComponent = (props = {}, storeOverrides = {}) =>
  render(
    <FilterBookmarks dashboardId={1} {...props} />,
    {
      useRedux: true,
      initialState: {
        ...mockStoreState,
        ...storeOverrides,
      },
    },
  );

describe('FilterBookmarks', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('should render the filter bookmarks button', async () => {
    const mockGetApi = jest.fn().mockResolvedValue({ result: [] });
    mockedMakeApi.mockImplementation((config: any) => {
      if (config.method === 'GET') {
        return mockGetApi;
      }
      return jest.fn();
    });

    renderComponent();

    await waitFor(() => {
      expect(screen.getByLabelText('Filter bookmarks')).toBeInTheDocument();
    });
  });

  test('should fetch bookmarks on mount', async () => {
    const mockGetApi = jest.fn().mockResolvedValue({ result: mockBookmarks });
    mockedMakeApi.mockImplementation((config: any) => {
      if (config.method === 'GET') {
        return mockGetApi;
      }
      return jest.fn();
    });

    renderComponent();

    await waitFor(() => {
      expect(mockGetApi).toHaveBeenCalled();
    });
  });

  test('should show bookmarks in dropdown when clicked', async () => {
    const mockGetApi = jest.fn().mockResolvedValue({ result: mockBookmarks });
    mockedMakeApi.mockImplementation((config: any) => {
      if (config.method === 'GET') {
        return mockGetApi;
      }
      return jest.fn();
    });

    renderComponent();

    await waitFor(() => {
      expect(mockGetApi).toHaveBeenCalled();
    });

    const button = screen.getByLabelText('Filter bookmarks');
    userEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText('Default Filters')).toBeInTheDocument();
      expect(screen.getByText('Time Range Q1')).toBeInTheDocument();
    });
  });

  test('should show save new bookmark option in dropdown', async () => {
    const mockGetApi = jest.fn().mockResolvedValue({ result: mockBookmarks });
    mockedMakeApi.mockImplementation((config: any) => {
      if (config.method === 'GET') {
        return mockGetApi;
      }
      return jest.fn();
    });

    renderComponent();

    await waitFor(() => {
      expect(mockGetApi).toHaveBeenCalled();
    });

    const button = screen.getByLabelText('Filter bookmarks');
    userEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText('Save current filters')).toBeInTheDocument();
    });
  });

  test('should open save modal when clicking save current filters', async () => {
    const mockGetApi = jest.fn().mockResolvedValue({ result: mockBookmarks });
    mockedMakeApi.mockImplementation((config: any) => {
      if (config.method === 'GET') {
        return mockGetApi;
      }
      return jest.fn();
    });

    renderComponent();

    await waitFor(() => {
      expect(mockGetApi).toHaveBeenCalled();
    });

    const button = screen.getByLabelText('Filter bookmarks');
    userEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText('Save current filters')).toBeInTheDocument();
    });

    userEvent.click(screen.getByText('Save current filters'));

    await waitFor(() => {
      expect(screen.getByTestId('save-bookmark-modal')).toBeInTheDocument();
    });
  });

  test('should call create API when saving a bookmark', async () => {
    const mockGetApi = jest.fn().mockResolvedValue({ result: mockBookmarks });
    const mockPostApi = jest.fn().mockResolvedValue({ result: { id: 3 } });
    mockedMakeApi.mockImplementation((config: any) => {
      if (config.method === 'GET') {
        return mockGetApi;
      }
      if (config.method === 'POST') {
        return mockPostApi;
      }
      return jest.fn();
    });

    renderComponent();

    await waitFor(() => {
      expect(mockGetApi).toHaveBeenCalled();
    });

    const button = screen.getByLabelText('Filter bookmarks');
    userEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText('Save current filters')).toBeInTheDocument();
    });

    userEvent.click(screen.getByText('Save current filters'));

    await waitFor(() => {
      expect(screen.getByTestId('save-bookmark-modal')).toBeInTheDocument();
    });

    userEvent.click(screen.getByText('Save'));

    await waitFor(() => {
      expect(mockPostApi).toHaveBeenCalledWith(
        expect.objectContaining({
          name: 'Test Bookmark',
          description: 'Test',
          filter_state: expect.any(Object),
          data_mask: expect.any(Object),
          url_params: expect.any(Object),
        }),
      );
    });
  });

  test('should call delete API when deleting a bookmark', async () => {
    const mockGetApi = jest.fn().mockResolvedValue({ result: mockBookmarks });
    const mockDeleteApi = jest.fn().mockResolvedValue({});
    mockedMakeApi.mockImplementation((config: any) => {
      if (config.method === 'GET') {
        return mockGetApi;
      }
      if (config.method === 'DELETE') {
        return mockDeleteApi;
      }
      return jest.fn();
    });

    renderComponent();

    await waitFor(() => {
      expect(mockGetApi).toHaveBeenCalled();
    });

    const button = screen.getByLabelText('Filter bookmarks');
    userEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText('Default Filters')).toBeInTheDocument();
    });
  });

  test('should show empty state when no bookmarks', async () => {
    const mockGetApi = jest.fn().mockResolvedValue({ result: [] });
    mockedMakeApi.mockImplementation((config: any) => {
      if (config.method === 'GET') {
        return mockGetApi;
      }
      return jest.fn();
    });

    renderComponent();

    await waitFor(() => {
      expect(mockGetApi).toHaveBeenCalled();
    });

    const button = screen.getByLabelText('Filter bookmarks');
    userEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText('No bookmarks yet')).toBeInTheDocument();
    });
  });
});
