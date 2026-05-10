import { Space } from 'antd';
import { REPAIR_STATUS_OPTIONS } from '../../../entities/repair-order';
import Button from '../../../shared/ui/Button/Button';
import { DatePicker, Input, Select } from '../../../shared/ui/FormItems';
import type { Schemas } from '../../../shared/api/generated';

import './OrdersToolbar.css';

export interface OrdersToolbarProps {
  status: Schemas.RepairStatus | undefined;
  clientSearch: string;
  deviceModel: string;
  canCreate: boolean;
  onStatusChange: (value: Schemas.RepairStatus | undefined) => void;
  onDateFromChange: (iso: string | undefined) => void;
  onDateToChange: (iso: string | undefined) => void;
  onClientSearchChange: (value: string) => void;
  onDeviceModelChange: (value: string) => void;
  onApply: () => void;
  onCreateOrder: () => void;
}

export function OrdersToolbar({
  status,
  clientSearch,
  deviceModel,
  canCreate,
  onStatusChange,
  onDateFromChange,
  onDateToChange,
  onClientSearchChange,
  onDeviceModelChange,
  onApply,
  onCreateOrder,
}: OrdersToolbarProps) {
  return (
    <div className="orders-filters">
      <Space wrap>
        <Select
          allowClear
          placeholder="Статус"
          options={REPAIR_STATUS_OPTIONS}
          value={status}
          onChange={v => onStatusChange(v)}
          className="orders-select"
        />
        <DatePicker
          placeholder="Дата с"
          onChange={d => onDateFromChange(d ? d.format('YYYY-MM-DD') : undefined)}
        />
        <DatePicker
          placeholder="Дата по"
          onChange={d => onDateToChange(d ? d.format('YYYY-MM-DD') : undefined)}
        />
        <Input
          placeholder="Клиент / телефон"
          value={clientSearch}
          onChange={e => onClientSearchChange(e.target.value)}
          className="orders-input"
        />
        <Input
          placeholder="Модель устройства"
          value={deviceModel}
          onChange={e => onDeviceModelChange(e.target.value)}
          className="orders-input"
        />
        <Button type="primary" title="Применить" onClick={onApply}>
          Применить
        </Button>
        {canCreate && (
          <Button type="default" title="Новая заявка" onClick={onCreateOrder}>
            Новая заявка
          </Button>
        )}
      </Space>
    </div>
  );
}
