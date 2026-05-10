import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Form, message } from 'antd';
import { z } from 'zod';
import { AdminUserModal } from '../../features/Modals/AdminUserModal';
import { api } from '../../shared/api/apiClient';
import { extractErrorMessage } from '../../shared/lib/errors/extractErrorMessage';
import Layout from '../../shared/ui/Layout/Layout';
import RoleGate from '../../shared/ui/RoleGate/RoleGate';
import { UsersTable } from '../../widgets/UsersTable';
import { UsersToolbar } from '../../widgets/UsersToolbar';
import type { Schemas } from '../../shared/api/generated';

import './UsersPage.css';

const createUserSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8),
  full_name: z.string().min(1),
  role: z.enum(['admin', 'master', 'reception']),
});

function UsersPageContent() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const pageSize = 20;
  const [modalOpen, setModalOpen] = useState(false);
  const [form] = Form.useForm();

  const { data: list, isLoading } = useQuery({
    queryKey: ['users', page],
    queryFn: async () =>
      api.get('/api/users/', {
        query: {
          page,
          page_size: pageSize,
          sort_by: 'created_at',
          sort_order: 'desc',
        },
      }),
  });

  const createMut = useMutation({
    mutationFn: (body: Schemas.AdminUserCreate) => api.post('/api/users/', { body }),
    onSuccess: () => {
      message.success('Пользователь создан');
      queryClient.invalidateQueries({ queryKey: ['users'] });
      setModalOpen(false);
      form.resetFields();
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка')),
  });

  const onCreate = async () => {
    const v = await form.validateFields();
    const parsed = createUserSchema.safeParse(v);
    if (!parsed.success) {
      message.error('Проверьте форму');
      return;
    }
    createMut.mutate(parsed.data);
  };

  return (
    <Layout title="Пользователи">
      <div className="users-page">
        <UsersToolbar onOpenCreate={() => setModalOpen(true)} />
        <UsersTable
          data={list?.items ?? []}
          page={page}
          pageSize={pageSize}
          total={list?.total ?? 0}
          isLoading={isLoading}
          onPageChange={setPage}
        />
        <AdminUserModal
          open={modalOpen}
          form={form}
          confirmLoading={createMut.isPending}
          onOk={onCreate}
          onCancel={() => setModalOpen(false)}
        />
      </div>
    </Layout>
  );
}

export default function UsersPage() {
  return (
    <RoleGate allowed={['admin']}>
      <UsersPageContent />
    </RoleGate>
  );
}
