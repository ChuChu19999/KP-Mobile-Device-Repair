import { Form } from 'antd';
import { USER_ROLE_LABELS } from '../../../../entities/user';
import { Input, Select } from '../../../../shared/ui/FormItems';
import { Modal } from '../../../../shared/ui/Modal';
import type { UserRole } from '../../../../shared/model/stores/auth-store';
import type { FormInstance } from 'antd/es/form';

export interface AdminUserModalProps {
  open: boolean;
  confirmLoading: boolean;
  form: FormInstance;
  onOk: () => void | Promise<void>;
  onCancel: () => void;
}

const roleOptions: { value: UserRole; label: string }[] = [
  { value: 'reception', label: USER_ROLE_LABELS.reception },
  { value: 'master', label: USER_ROLE_LABELS.master },
  { value: 'admin', label: USER_ROLE_LABELS.admin },
];

export function AdminUserModal({
  open,
  confirmLoading,
  form,
  onOk,
  onCancel,
}: AdminUserModalProps) {
  if (!open) return null;

  return (
    <Modal
      header="Новый пользователь"
      onClose={onCancel}
      onCancel={onCancel}
      onSave={onOk}
      saveLoading={confirmLoading}
      saveButtonText="Создать"
      modalWidth="550"
      showEditButton={false}
      editable={false}
    >
      <Form form={form} layout="vertical" style={{ width: '100%' }}>
        <Form.Item name="full_name" label="ФИО" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
        <Form.Item name="email" label="Email" rules={[{ required: true }]}>
          <Input autoComplete="off" />
        </Form.Item>
        <Form.Item name="password" label="Пароль" rules={[{ required: true }]}>
          <Input.Password />
        </Form.Item>
        <Form.Item name="role" label="Роль" rules={[{ required: true }]}>
          <Select options={roleOptions} />
        </Form.Item>
      </Form>
    </Modal>
  );
}
