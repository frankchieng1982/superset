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
import SaveBookmarkModal from './SaveBookmarkModal';

const mockExistingBookmarks = [
  {
    id: 1,
    uuid: 'uuid-1',
    dashboard_id: 1,
    user_id: 1,
    name: 'Existing Bookmark',
    description: 'Existing description',
    filter_state: {},
    data_mask: {},
    url_params: {},
    created_on: '2024-01-01T00:00:00Z',
    changed_on: '2024-01-01T00:00:00Z',
  },
];

const defaultProps = {
  dashboardId: 1,
  existingBookmarks: [],
  onSave: jest.fn(),
  onHide: jest.fn(),
  editBookmark: null,
};

const renderComponent = (props = {}) =>
  render(
    <SaveBookmarkModal {...defaultProps} {...props} />,
    { useRedux: true },
  );

describe('SaveBookmarkModal', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('should render the modal with correct title for creating', () => {
    renderComponent();

    expect(screen.getByText('Save filter bookmark')).toBeInTheDocument();
  });

  test('should render the modal with correct title for editing', () => {
    renderComponent({
      editBookmark: mockExistingBookmarks[0],
    });

    expect(screen.getByText('Edit filter bookmark')).toBeInTheDocument();
  });

  test('should have name and description fields', () => {
    renderComponent();

    expect(screen.getByLabelText('Bookmark name')).toBeInTheDocument();
    expect(screen.getByLabelText('Description (optional)')).toBeInTheDocument();
  });

  test('should pre-fill fields when editing', () => {
    renderComponent({
      editBookmark: mockExistingBookmarks[0],
    });

    expect(screen.getByLabelText('Bookmark name')).toHaveValue('Existing Bookmark');
    expect(screen.getByLabelText('Description (optional)')).toHaveValue('Existing description');
  });

  test('should disable save button when name is empty', () => {
    renderComponent();

    const saveButton = screen.getByText('Save');
    expect(saveButton.closest('button')).toBeDisabled();
  });

  test('should enable save button when name is entered', () => {
    renderComponent();

    const nameInput = screen.getByLabelText('Bookmark name');
    userEvent.type(nameInput, 'Test Bookmark');

    const saveButton = screen.getByText('Save');
    expect(saveButton.closest('button')).not.toBeDisabled();
  });

  test('should show error when name is duplicate', async () => {
    renderComponent({
      existingBookmarks: mockExistingBookmarks,
    });

    const nameInput = screen.getByLabelText('Bookmark name');
    userEvent.type(nameInput, 'Existing Bookmark');

    await waitFor(() => {
      expect(screen.getByText('A bookmark with this name already exists')).toBeInTheDocument();
    });

    const saveButton = screen.getByText('Save');
    expect(saveButton.closest('button')).toBeDisabled();
  });

  test('should not show error when editing with same name', async () => {
    renderComponent({
      existingBookmarks: mockExistingBookmarks,
      editBookmark: mockExistingBookmarks[0],
    });

    await waitFor(() => {
      expect(
        screen.queryByText('A bookmark with this name already exists'),
      ).not.toBeInTheDocument();
    });
  });

  test('should call onSave with correct data when saving', async () => {
    const onSave = jest.fn();
    renderComponent({ onSave });

    const nameInput = screen.getByLabelText('Bookmark name');
    userEvent.type(nameInput, 'Test Bookmark');

    const descInput = screen.getByLabelText('Description (optional)');
    userEvent.type(descInput, 'Test description');

    const saveButton = screen.getByText('Save');
    userEvent.click(saveButton);

    await waitFor(() => {
      expect(onSave).toHaveBeenCalledWith({
        name: 'Test Bookmark',
        description: 'Test description',
      });
    });
  });

  test('should call onHide when cancel is clicked', () => {
    const onHide = jest.fn();
    renderComponent({ onHide });

    const cancelButton = screen.getByText('Cancel');
    userEvent.click(cancelButton);

    expect(onHide).toHaveBeenCalled();
  });

  test('should trim whitespace from name', async () => {
    const onSave = jest.fn();
    renderComponent({ onSave });

    const nameInput = screen.getByLabelText('Bookmark name');
    userEvent.type(nameInput, '  Test Bookmark  ');

    const saveButton = screen.getByText('Save');
    userEvent.click(saveButton);

    await waitFor(() => {
      expect(onSave).toHaveBeenCalledWith({
        name: 'Test Bookmark',
        description: '',
      });
    });
  });

  test('should disable save button when name is only whitespace', () => {
    renderComponent();

    const nameInput = screen.getByLabelText('Bookmark name');
    userEvent.type(nameInput, '   ');

    const saveButton = screen.getByText('Save');
    expect(saveButton.closest('button')).toBeDisabled();
  });
});
