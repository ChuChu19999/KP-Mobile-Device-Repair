import { Card, Space, Typography } from 'antd';
import dayjs from 'dayjs';

import './OrderDetailSummary.css';

export interface OrderDetailSummaryProps {
  clientName?: string | null;
  clientPhone?: string | null;
  deviceModel?: string | null;
  intakeDate: string;
  totalRub?: string | null;
}

export function OrderDetailSummary({
  clientName,
  clientPhone,
  deviceModel,
  intakeDate,
  totalRub,
}: OrderDetailSummaryProps) {
  const intakeDay = dayjs(intakeDate);
  const intakeLabel = intakeDay.isValid() ? intakeDay.format('DD.MM.YYYY') : intakeDate;

  return (
    <Card className="order-detail-card" title="Карточка">
      <Space direction="vertical" size="small">
        <Typography.Text>
          Клиент: {clientName} ({clientPhone})
        </Typography.Text>
        <Typography.Text>Модель: {deviceModel}</Typography.Text>
        <Typography.Text>Дата приёмки: {intakeLabel}</Typography.Text>
        <Typography.Text>Сумма работ: {totalRub} ₽</Typography.Text>
      </Space>
    </Card>
  );
}
