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
import { useState, useEffect } from 'react';
import { t } from '@apache-superset/core/translation';
import { css } from '@apache-superset/core/theme';
import {
  Form,
  Input,
  Icons,
} from '@superset-ui/core/components';
import { StandardModal, MODAL_STANDARD_WIDTH } from 'src/components/Modal/StandardModal';
import {
  DashboardFilterBookmark,
  DashboardFilterBookmarkCreate,
} from 'src/dashboard/types';

interface SaveBookmarkModalProps {
  show: boolean;
  onHide: () => void;
  onSave: (data: DashboardFilterBookmarkCreate) => Promise<DashboardFilterBookmark>;
  existingBookmarks: DashboardFilterBookmark[];
  bookmarkToEdit?: DashboardFilterBookmark | null;
}

const { TextArea } = Input;

export function SaveBookmarkModal({
  show,
  onHide,
  onSave,
  existingBookmarks,
  bookmarkToEdit = null,
}: SaveBookmarkModalProps) {
  const [form] = Form.useForm();
  const [saving, setSaving] = useState(false);
  const isEditMode = !!bookmarkToEdit;

  useEffect(() => {
    if (show) {
      form.resetFields();
      if (bookmarkToEdit) {
        form.setFieldsValue({
          name: bookmarkToEdit.name,
          description: bookmarkToEdit.description || '',
        });
      }
    }
  }, [show, form, bookmarkToEdit]);

  const validateName = (_: any, value: string) => {
    if (!value || value.trim() === '') {
      return Promise.reject(t('Bookmark name is required'));
    }
    const existingName = existingBookmarks.find(
      b =>
        b.name.trim().toLowerCase() === value.trim().toLowerCase() &&
        (!bookmarkToEdit || b.id !== bookmarkToEdit.id),
    );
    if (existingName) {
      return Promise.reject(t('A bookmark with this name already exists'));
    }
    return Promise.resolve();
  };

  const handleSave = async () => {
    try {
      const values = await form.validateFields();
      setSaving(true);

      await onSave({
        name: values.name.trim(),
        description: values.description || undefined,
        filterState: {},
      });

      onHide();
    } catch (error) {
      console.error('Failed to save bookmark:', error);
    } finally {
      setSaving(false);
    }
  };

  return (
    <StandardModal
      show={show}
      onHide={onHide}
      onSave={handleSave}
      saveLoading={saving}
      title={
        <>
          <Icons.SaveOutlined
            css={css`
              margin-right: 8px;
            `}
          />
          {isEditMode ? t('Edit filter bookmark') : t('Save current filters as bookmark')}
        </>
      }
      width={MODAL_STANDARD_WIDTH}
      isEditMode={isEditMode}
    >
      <Form
        form={form}
        layout="vertical"
        css={css`
          padding: 24px;
        `}
      >
        <Form.Item
          name="name"
          label={t('Bookmark name')}
          required
          rules={[{ validator: validateName }]}
        >
          <Input
            placeholder={t('Enter a name for this bookmark')}
            maxLength={255}
          />
        </Form.Item>
        <Form.Item name="description" label={t('Description')}>
          <TextArea
            placeholder={t('Optional description for this bookmark')}
            rows={3}
            maxLength={500}
          />
        </Form.Item>
      </Form>
    </StandardModal>
  );
}
