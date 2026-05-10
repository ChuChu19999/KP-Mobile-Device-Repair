import { useMemo } from 'react';
import { USER_ROLE_LABELS } from '../../../entities/user';
import { ServerDataTable } from '../../../shared/ui/ServerDataTable/ServerDataTable';
import type { Schemas } from '../../../shared/api/generated';
import type { UserRole } from '../../../shared/model/stores/auth-store';
import type { ColumnDef } from '@tanstack/react-table';

export interface UsersTableProps {
  data: Schemas.UserResponse[];
  page: number;
  pageSize: number;
  total: number;
  isLoading: boolean;
  onPageChange: (page: number) => void;
}

export function UsersTable({
  data,
  page,
  pageSize,
  total,
  isLoading,
  onPageChange,
}: UsersTableProps) {
  const columns = useMemo<ColumnDef<Schemas.UserResponse>[]>(
    () => [
      { accessorKey: 'email', header: 'Email' },
      { accessorKey: 'full_name', header: 'ФИО' },
      {
        accessorKey: 'role',
        header: 'Роль',
        cell: ({ getValue }) => USER_ROLE_LABELS[getValue() as UserRole] ?? getValue(),
      },
      {
        accessorKey: 'is_active',
        header: 'Активен',
        cell: ({ getValue }) => (getValue() ? 'Да' : 'Нет'),
      },
    ],
    []
  );

  return (
    <ServerDataTable<Schemas.UserResponse>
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
