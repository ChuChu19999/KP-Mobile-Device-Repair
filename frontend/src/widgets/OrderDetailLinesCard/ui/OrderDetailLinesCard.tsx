import { Card } from 'antd';
import Button from '../../../shared/ui/Button/Button';
import type { Schemas } from '../../../shared/api/generated';

import './OrderDetailLinesCard.css';

export interface OrderDetailLinesCardProps {
  lines: Schemas.OrderLineResponse[];
  onAdd: () => void;
  onRemoveLine: (lineId: string) => void;
}

export function OrderDetailLinesCard({ lines, onAdd, onRemoveLine }: OrderDetailLinesCardProps) {
  return (
    <Card
      className="order-detail-card"
      title="Выполненные работы"
      extra={
        <Button type="primary" onClick={onAdd}>
          Добавить работу
        </Button>
      }
    >
      <ul className="order-lines-list">
        {lines.map(line => (
          <li key={line.id} className="order-lines-item">
            <span>
              {line.service_name} × {line.quantity} = {line.line_total_rub} ₽
            </span>
            <Button type="link" danger size="small" onClick={() => onRemoveLine(line.id)}>
              Удалить
            </Button>
          </li>
        ))}
      </ul>
    </Card>
  );
}
