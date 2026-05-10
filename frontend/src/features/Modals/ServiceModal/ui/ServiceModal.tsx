import { Form } from 'antd';
import { Input } from '../../../../shared/ui/FormItems';
import { Modal } from '../../../../shared/ui/Modal';
import type { FormInstance } from 'antd/es/form';

export interface ServiceModalProps {
  open: boolean;
  title: string;
  confirmLoading: boolean;
  form: FormInstance;
  onOk: () => void | Promise<void>;
  onCancel: () => void;
}

export function ServiceModal({
  open,
  title,
  confirmLoading,
  form,
  onOk,
  onCancel,
}: ServiceModalProps) {
  if (!open) return null;

  return (
    <Modal
      header={title}
      onClose={onCancel}
      onCancel={onCancel}
      onSave={onOk}
      saveLoading={confirmLoading}
      saveButtonText="Сохранить"
      modalWidth="450"
      showEditButton={false}
      editable={false}
    >
      <Form form={form} layout="vertical" style={{ width: '100%' }}>
        <Form.Item name="name" label="Название" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
        <Form.Item name="price_rub" label="Цена, ₽" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
      </Form>
    </Modal>
  );
}
