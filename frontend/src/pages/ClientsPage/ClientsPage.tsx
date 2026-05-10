import { useCallback, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Form, message } from 'antd';
import { z } from 'zod';
import ConfirmationModal from '../../entities/ConfirmationModal/ui/ConfirmationModal';
import { ClientModal } from '../../features/Modals/ClientModal';
import { api } from '../../shared/api/apiClient';
import { useAuthStore } from '../../shared/model/stores/auth-store';
import Layout from '../../shared/ui/Layout/Layout';
import { ClientsTable } from '../../widgets/ClientsTable';
import { ClientsToolbar } from '../../widgets/ClientsToolbar';
import type { Schemas } from '../../shared/api/generated';

import './ClientsPage.css';

const clientFormSchema = z.object({
  full_name: z.string().min(1),
  phone: z.string().min(5),
  email: z.string().email().optional().or(z.literal('')),
  note: z.string().optional(),
});

export default function ClientsPage() {
  const role = useAuthStore(s => s.role);
  const canEdit = role === 'admin' || role === 'reception';
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const pageSize = 20;
  const [search, setSearch] = useState('');
  const [phone, setPhone] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Schemas.ClientResponse | null>(null);
  const [pendingDelete, setPendingDelete] = useState<Schemas.ClientResponse | null>(null);
  const [form] = Form.useForm();

  const { data, isLoading } = useQuery({
    queryKey: ['clients', page, pageSize, search, phone],
    queryFn: async () =>
      api.get('/api/clients/', {
        query: {
          page,
          page_size: pageSize,
          sort_by: 'created_at',
          sort_order: 'desc',
          search: search || null,
          phone: phone || null,
        },
      }),
  });

  const createMut = useMutation({
    mutationFn: (body: Schemas.ClientCreate) => api.post('/api/clients/', { body }),
    onSuccess: () => {
      message.success('Клиент создан');
      queryClient.invalidateQueries({ queryKey: ['clients'] });
      setModalOpen(false);
    },
    onError: (e: Error) => message.error(e.message),
  });

  const updateMut = useMutation({
    mutationFn: ({ id, body }: { id: string; body: Schemas.ClientUpdate }) =>
      api.patch('/api/clients/{client_id}/', { path: { client_id: id }, body }),
    onSuccess: () => {
      message.success('Сохранено');
      queryClient.invalidateQueries({ queryKey: ['clients'] });
      setModalOpen(false);
    },
    onError: (e: Error) => message.error(e.message),
  });

  const deleteMut = useMutation({
    mutationFn: (id: string) =>
      api.delete('/api/clients/{client_id}/', { path: { client_id: id } }),
    onSuccess: () => {
      message.success('Удалено');
      queryClient.invalidateQueries({ queryKey: ['clients'] });
    },
    onError: (e: Error) => message.error(e.message),
  });

  const openCreate = () => {
    setEditing(null);
    form.resetFields();
    setModalOpen(true);
  };

  const openEdit = useCallback(
    (c: Schemas.ClientResponse) => {
      setEditing(c);
      form.setFieldsValue({
        full_name: c.full_name,
        phone: c.phone,
        email: c.email ?? '',
        note: c.note ?? '',
      });
      setModalOpen(true);
    },
    [form]
  );

  const confirmDelete = useCallback((c: Schemas.ClientResponse) => {
    setPendingDelete(c);
  }, []);

  const onModalOk = async () => {
    const v = await form.validateFields();
    const parsed = clientFormSchema.safeParse({
      ...v,
      email: v.email || undefined,
    });
    if (!parsed.success) {
      message.error('Проверьте поля формы');
      return;
    }
    const body = {
      full_name: parsed.data.full_name,
      phone: parsed.data.phone,
      email: parsed.data.email || null,
      note: parsed.data.note || null,
    };
    if (editing) {
      updateMut.mutate({ id: editing.id, body });
    } else {
      createMut.mutate(body);
    }
  };

  return (
    <Layout title="Клиенты">
      <div className="clients-page">
        <ClientsToolbar
          search={search}
          phone={phone}
          canEdit={canEdit}
          onSearchChange={setSearch}
          onPhoneChange={setPhone}
          onApply={() => {
            setPage(1);
            queryClient.invalidateQueries({ queryKey: ['clients'] });
          }}
          onCreate={openCreate}
        />
        <ClientsTable
          data={data?.items ?? []}
          page={page}
          pageSize={pageSize}
          total={data?.total ?? 0}
          isLoading={isLoading}
          canEdit={canEdit}
          onPageChange={setPage}
          onEdit={openEdit}
          onDelete={confirmDelete}
        />
        <ClientModal
          open={modalOpen}
          title={editing ? 'Редактирование' : 'Новый клиент'}
          form={form}
          confirmLoading={createMut.isPending || updateMut.isPending}
          onOk={onModalOk}
          onCancel={() => setModalOpen(false)}
        />
        <ConfirmationModal
          open={pendingDelete !== null}
          title="Удалить клиента?"
          message={pendingDelete?.full_name ?? ''}
          confirmText="Удалить"
          confirmDanger
          onCancel={() => setPendingDelete(null)}
          onConfirm={() => {
            if (pendingDelete) {
              deleteMut.mutate(pendingDelete.id);
            }
            setPendingDelete(null);
          }}
        />
      </div>
    </Layout>
  );
}
