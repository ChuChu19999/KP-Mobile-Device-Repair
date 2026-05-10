import { Form } from 'antd';
import { Input } from '../../../../shared/ui/FormItems';
import { Modal } from '../../../../shared/ui/Modal';
import type { Schemas } from '../../../../shared/api/generated';
import type { FormInstance } from 'antd/es/form';

export interface ClientModalProps {
  open: boolean;
  title: string;
  confirmLoading: boolean;
  form: FormInstance;
  onOk: () => void | Promise<void>;
  onCancel: () => void;
}

export function ClientModal({
  open,
  title,
  confirmLoading,
  form,
  onOk,
  onCancel,
}: ClientModalProps) {
  if (!open) return null;

  return (
    <Modal
      header={title}
      onClose={onCancel}
      onCancel={onCancel}
      onSave={onOk}
      saveLoading={confirmLoading}
      saveButtonText="Сохранить"
      modalWidth="550"
      showEditButton={false}
      editable={false}
    >
      <Form form={form} layout="vertical" style={{ width: '100%' }}>
        <Form.Item name="full_name" label="ФИО" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
        <Form.Item name="phone" label="Телефон" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
        <Form.Item name="email" label="Email">
          <Input autoComplete="off" />
        </Form.Item>
        <Form.Item name="note" label="Заметка">
          <Input.TextArea rows={3} />
        </Form.Item>
      </Form>
    </Modal>
  );
}

export type ClientModalValues = Pick<
  Schemas.ClientCreate,
  'full_name' | 'phone' | 'email' | 'note'
>;
