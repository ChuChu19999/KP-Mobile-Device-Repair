import { useMemo } from 'react';
import { Space } from 'antd';
import Button from '../../../shared/ui/Button/Button';
import { ServerDataTable } from '../../../shared/ui/ServerDataTable/ServerDataTable';
import type { Schemas } from '../../../shared/api/generated';
import type { ColumnDef } from '@tanstack/react-table';

export interface ClientsTableProps {
  data: Schemas.ClientResponse[];
  page: number;
  pageSize: number;
  total: number;
  isLoading: boolean;
  canEdit: boolean;
  onPageChange: (page: number) => void;
  onEdit: (row: Schemas.ClientResponse) => void;
  onDelete: (row: Schemas.ClientResponse) => void;
}

export function ClientsTable({
  data,
  page,
  pageSize,
  total,
  isLoading,
  canEdit,
  onPageChange,
  onEdit,
  onDelete,
}: ClientsTableProps) {
  const columns = useMemo<ColumnDef<Schemas.ClientResponse>[]>(
    () => [
      { accessorKey: 'full_name', header: 'ФИО' },
      { accessorKey: 'phone', header: 'Телефон' },
      { accessorKey: 'email', header: 'Email' },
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
    [canEdit, onDelete, onEdit]
  );

  return (
    <ServerDataTable<Schemas.ClientResponse>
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
