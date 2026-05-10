import { useMemo } from 'react';
import { Space } from 'antd';
import Button from '../../../shared/ui/Button/Button';
import { ServerDataTable } from '../../../shared/ui/ServerDataTable/ServerDataTable';
import type { Schemas } from '../../../shared/api/generated';
import type { ColumnDef } from '@tanstack/react-table';

export interface DevicesTableProps {
  data: Schemas.DeviceResponse[];
  clients: Schemas.ClientResponse[] | undefined;
  page: number;
  pageSize: number;
  total: number;
  isLoading: boolean;
  canEdit: boolean;
  onPageChange: (page: number) => void;
  onEdit: (row: Schemas.DeviceResponse) => void;
  onDelete: (row: Schemas.DeviceResponse) => void;
}

export function DevicesTable({
  data,
  clients,
  page,
  pageSize,
  total,
  isLoading,
  canEdit,
  onPageChange,
  onEdit,
  onDelete,
}: DevicesTableProps) {
  const columns = useMemo<ColumnDef<Schemas.DeviceResponse>[]>(
    () => [
      { accessorKey: 'manufacturer', header: 'Производитель' },
      { accessorKey: 'model', header: 'Модель' },
      { accessorKey: 'imei_or_serial', header: 'IMEI / серийный' },
      {
        accessorKey: 'client_id',
        header: 'Клиент',
        cell: ({ row }) => {
          const cid = row.original.client_id;
          const name = clients?.find(c => c.id === cid)?.full_name;
          return name ?? cid.slice(0, 8);
        },
      },
      {
        id: 'actions',
        header: 'Действия',
        cell: ({ row }) => (
          <Space>
            {canEdit && (
              <>
                <Button type="link" onClick={() => onEdit(row.original)}>
                  Изменить
                </Button>
                <Button type="link" danger onClick={() => onDelete(row.original)}>
                  Удалить
                </Button>
              </>
            )}
          </Space>
        ),
      },
    ],
    [canEdit, clients, onDelete, onEdit]
  );

  return (
    <ServerDataTable<Schemas.DeviceResponse>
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
