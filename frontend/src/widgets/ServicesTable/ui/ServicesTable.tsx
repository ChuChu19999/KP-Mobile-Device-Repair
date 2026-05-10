import { useMemo } from 'react';
import { Space } from 'antd';
import Button from '../../../shared/ui/Button/Button';
import { ServerDataTable } from '../../../shared/ui/ServerDataTable/ServerDataTable';
import type { Schemas } from '../../../shared/api/generated';
import type { ColumnDef } from '@tanstack/react-table';

export interface ServicesTableProps {
  data: Schemas.ServiceResponse[];
  page: number;
  pageSize: number;
  total: number;
  isLoading: boolean;
  isAdmin: boolean;
  onPageChange: (page: number) => void;
  onEdit: (row: Schemas.ServiceResponse) => void;
  onDelete: (row: Schemas.ServiceResponse) => void;
}

export function ServicesTable({
  data,
  page,
  pageSize,
  total,
  isLoading,
  isAdmin,
  onPageChange,
  onEdit,
  onDelete,
}: ServicesTableProps) {
  const columns = useMemo<ColumnDef<Schemas.ServiceResponse>[]>(
    () => [
      { accessorKey: 'name', header: 'Наименование' },
      {
        accessorKey: 'price_rub',
        header: 'Цена, ₽',
        cell: ({ getValue }) => String(getValue()),
      },
      {
        id: 'actions',
        header: 'Действия',
        cell: ({ row }) =>
          isAdmin ? (
            <Space>
              <Button type="link" onClick={() => onEdit(row.original)}>
                Изменить
              </Button>
              <Button type="link" danger onClick={() => onDelete(row.original)}>
                Удалить
              </Button>
            </Space>
          ) : null,
      },
    ],
    [isAdmin, onDelete, onEdit]
  );

  return (
    <ServerDataTable<Schemas.ServiceResponse>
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
