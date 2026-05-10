import { useMemo } from 'react';
import { REPAIR_STATUS_LABELS } from '../../../entities/repair-order';
import Button from '../../../shared/ui/Button/Button';
import { ServerDataTable } from '../../../shared/ui/ServerDataTable/ServerDataTable';
import type { Schemas } from '../../../shared/api/generated';
import type { ColumnDef } from '@tanstack/react-table';

export interface OrdersTableProps {
  data: Schemas.RepairOrderResponse[];
  page: number;
  pageSize: number;
  total: number;
  isLoading: boolean;
  onPageChange: (page: number) => void;
  onOpenRow: (orderId: string) => void;
}

export function OrdersTable({
  data,
  page,
  pageSize,
  total,
  isLoading,
  onPageChange,
  onOpenRow,
}: OrdersTableProps) {
  const columns = useMemo<ColumnDef<Schemas.RepairOrderResponse>[]>(
    () => [
      {
        accessorKey: 'intake_date',
        header: 'Дата приёмки',
      },
      {
        accessorKey: 'status',
        header: 'Статус',
        cell: ({ getValue }) =>
          REPAIR_STATUS_LABELS[getValue() as Schemas.RepairStatus] ?? getValue(),
      },
      { accessorKey: 'client_name', header: 'Клиент' },
      { accessorKey: 'client_phone', header: 'Телефон' },
      { accessorKey: 'device_model', header: 'Модель' },
      {
        id: 'open',
        header: '',
        cell: ({ row }) => (
          <Button type="link" onClick={() => onOpenRow(row.original.id)}>
            Открыть
          </Button>
        ),
      },
    ],
    [onOpenRow]
  );

  return (
    <ServerDataTable<Schemas.RepairOrderResponse>
      columns={columns}
      data={data}
      page={page}
      pageSize={pageSize}
      total={total}
      isLoading={isLoading}
      onPageChange={onPageChange}
    />
  );
}
