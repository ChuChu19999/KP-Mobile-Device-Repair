import { Space } from 'antd';
import Button from '../../../shared/ui/Button/Button';
import { Input } from '../../../shared/ui/FormItems';

import './ClientsToolbar.css';

export interface ClientsToolbarProps {
  search: string;
  phone: string;
  canEdit: boolean;
  onSearchChange: (value: string) => void;
  onPhoneChange: (value: string) => void;
  onApply: () => void;
  onCreate: () => void;
}

export function ClientsToolbar({
  search,
  phone,
  canEdit,
  onSearchChange,
  onPhoneChange,
  onApply,
  onCreate,
}: ClientsToolbarProps) {
  return (
    <div className="clients-toolbar">
      <Space wrap>
        <Input
          placeholder="Поиск: ФИО, телефон, email"
          value={search}
          onChange={e => onSearchChange(e.target.value)}
          className="clients-filter"
        />
        <Input
          placeholder="Телефон (часть)"
          value={phone}
          onChange={e => onPhoneChange(e.target.value)}
          className="clients-filter"
        />
        <Button type="default" title="Применить" onClick={onApply}>
          Применить
        </Button>
        {canEdit && (
          <Button type="primary" title="Новый клиент" onClick={onCreate}>
            Новый клиент
          </Button>
        )}
      </Space>
    </div>
  );
}
