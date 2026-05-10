import { Card, Form } from 'antd';
import { REPAIR_STATUS_OPTIONS } from '../../../entities/repair-order';
import Button from '../../../shared/ui/Button/Button';
import { Input, Select } from '../../../shared/ui/FormItems';
import type { Schemas } from '../../../shared/api/generated';
import type { FormInstance } from 'antd/es/form';

import './OrderDetailStatusCard.css';

export interface OrderDetailStatusCardProps {
  form: FormInstance;
  formKey: string;
  initialStatus: Schemas.RepairStatus;
  initialProblemDescription: string;
  loading: boolean;
  onSave: () => void;
}

export function OrderDetailStatusCard({
  form,
  formKey,
  initialStatus,
  initialProblemDescription,
  loading,
  onSave,
}: OrderDetailStatusCardProps) {
  return (
    <Card className="order-detail-card" title="Статус и описание">
      <Form
        key={formKey}
        form={form}
        layout="vertical"
        initialValues={{
          status: initialStatus,
          problem_description: initialProblemDescription,
        }}
      >
        <Form.Item name="status" label="Статус">
          <Select options={REPAIR_STATUS_OPTIONS} />
        </Form.Item>
        <Form.Item name="problem_description" label="Описание неисправности">
          <Input.TextArea rows={4} />
        </Form.Item>
        <Button type="primary" title="Сохранить" loading={loading} onClick={onSave}>
          Сохранить
        </Button>
      </Form>
    </Card>
  );
}
