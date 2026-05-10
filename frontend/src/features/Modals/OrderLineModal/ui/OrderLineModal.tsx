import { Form } from 'antd';
import { Input, Select } from '../../../../shared/ui/FormItems';
import { Modal } from '../../../../shared/ui/Modal';
import type { Schemas } from '../../../../shared/api/generated';
import type { FormInstance } from 'antd/es/form';

export interface OrderLineModalProps {
  open: boolean;
  confirmLoading: boolean;
  form: FormInstance;
  serviceOptions: { label: string; value: string }[];
  services: Schemas.ServiceResponse[];
  onOk: () => void | Promise<void>;
  onCancel: () => void;
}

export function OrderLineModal({
  open,
  confirmLoading,
  form,
  serviceOptions,
  services,
  onOk,
  onCancel,
}: OrderLineModalProps) {
  if (!open) return null;

  return (
    <Modal
      header="Добавить работу"
      onClose={onCancel}
      onCancel={onCancel}
      onSave={onOk}
      saveLoading={confirmLoading}
      saveButtonText="Добавить"
      modalWidth="550"
      showEditButton={false}
      editable={false}
    >
      <Form form={form} layout="vertical" style={{ width: '100%' }}>
        <Form.Item name="service_id" label="Услуга" rules={[{ required: true }]}>
          <Select
            options={serviceOptions}
            showSearch
            optionFilterProp="label"
            onChange={val => {
              const svc = services.find(i => i.id === val);
              if (svc) {
                form.setFieldValue('unit_price_rub', String(svc.price_rub));
              }
            }}
          />
        </Form.Item>
        <Form.Item name="quantity" label="Количество" rules={[{ required: true }]}>
          <Input type="number" min={1} />
        </Form.Item>
        <Form.Item name="unit_price_rub" label="Цена за ед., ₽" rules={[{ required: true }]}>
          <Input />
        </Form.Item>
      </Form>
    </Modal>
  );
}
