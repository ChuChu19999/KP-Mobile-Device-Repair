import { Space } from 'antd';
import Button from '../../../shared/ui/Button/Button';
import { Input, Select } from '../../../shared/ui/FormItems';

import './DevicesToolbar.css';

export interface DevicesToolbarProps {
  clientId: string | undefined;
  modelSearch: string;
  clientOptions: { label: string; value: string }[];
  canEdit: boolean;
  onClientChange: (value: string | undefined) => void;
  onModelSearchChange: (value: string) => void;
  onApply: () => void;
  onCreate: () => void;
}

export function DevicesToolbar({
  clientId,
  modelSearch,
  clientOptions,
  canEdit,
  onClientChange,
  onModelSearchChange,
  onApply,
  onCreate,
}: DevicesToolbarProps) {
  return (
    <div className="devices-toolbar">
      <Space wrap>
        <Select
          allowClear
          placeholder="Клиент"
          options={clientOptions}
          value={clientId}
          onChange={v => onClientChange(v)}
          className="devices-filter-select"
          showSearch
          optionFilterProp="label"
        />
        <Input
          placeholder="Модель (поиск)"
          value={modelSearch}
          onChange={e => onModelSearchChange(e.target.value)}
          className="devices-filter-input"
        />
        <Button type="default" title="Применить" onClick={onApply}>
          Применить
        </Button>
        {canEdit && (
          <Button type="primary" title="Новое устройство" onClick={onCreate}>
            Новое устройство
          </Button>
        )}
      </Space>
    </div>
  );
}
