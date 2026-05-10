import { Space } from 'antd';
import Button from '../../../shared/ui/Button/Button';
import { Input } from '../../../shared/ui/FormItems';

import './ServicesToolbar.css';

export interface ServicesToolbarProps {
  nameSearch: string;
  isAdmin: boolean;
  onNameSearchChange: (value: string) => void;
  onApply: () => void;
  onCreate: () => void;
}

export function ServicesToolbar({
  nameSearch,
  isAdmin,
  onNameSearchChange,
  onApply,
  onCreate,
}: ServicesToolbarProps) {
  return (
    <div className="services-toolbar">
      <Space wrap>
        <Input
          placeholder="Название услуги"
          value={nameSearch}
          onChange={e => onNameSearchChange(e.target.value)}
          className="services-filter"
        />
        <Button type="default" title="Применить" onClick={onApply}>
          Применить
        </Button>
        {isAdmin && (
          <Button type="primary" title="Новая услуга" onClick={onCreate}>
            Новая услуга
          </Button>
        )}
      </Space>
    </div>
  );
}
