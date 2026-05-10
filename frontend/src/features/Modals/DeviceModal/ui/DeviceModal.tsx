import { Form } from 'antd';
import { Input, Select } from '../../../../shared/ui/FormItems';
import { Modal } from '../../../../shared/ui/Modal';
import type { FormInstance } from 'antd/es/form';

export interface DeviceModalProps {
  open: boolean;
  title: string;
  width: number;
  confirmLoading: boolean;
  form: FormInstance;
  clientOptions: { label: string; value: string }[];
  clientSelectDisabled: boolean;
  onOk: () => void | Promise<void>;
  onCancel: () => void;
}

export function DeviceModal({
  open,
  title,
  width,
  confirmLoading,
  form,
  clientOptions,
  clientSelectDisabled,
  onOk,
  onCancel,
}: DeviceModalProps) {
  if (!open) return null;

  return (
    <Modal
      header={title}
      onClose={onCancel}
      onCancel={onCancel}
      onSave={onOk}
      saveLoading={confirmLoading}
      saveButtonText="Сохранить"
      style={{ width }}
      showEditButton={false}
      editable={false}
    >
      <Form form={form} layout="vertical" style={{ width: '100%' }}>
        <Form.Item
          name="client_id"
          label="Клиент"
          rules={[{ required: true, message: 'Выберите клиента' }]}
        >
          <Select
            disabled={clientSelectDisabled}
            options={clientOptions}
            showSearch
            optionFilterProp="label"
          />
        </Form.Item>
        <Form.Item name="manufacturer" label="Производитель" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
        <Form.Item name="model" label="Модель" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
        <Form.Item name="imei_or_serial" label="IMEI / серийный" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
        <Form.Item
          name="intake_condition"
          label="Состояние при приёмке"
          rules={[{ required: true }]}
        >
          <Input.TextArea rows={3} />
        </Form.Item>
      </Form>
    </Modal>
  );
}
