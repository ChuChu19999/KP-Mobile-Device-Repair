import { useCallback, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Form, message } from 'antd';
import { z } from 'zod';
import ConfirmationModal from '../../entities/ConfirmationModal/ui/ConfirmationModal';
import { ServiceModal } from '../../features/Modals/ServiceModal';
import { api } from '../../shared/api/apiClient';
import { extractErrorMessage } from '../../shared/lib/errors/extractErrorMessage';
import { useAuthStore } from '../../shared/model/stores/auth-store';
import Layout from '../../shared/ui/Layout/Layout';
import { ServicesTable } from '../../widgets/ServicesTable';
import { ServicesToolbar } from '../../widgets/ServicesToolbar';
import type { Schemas } from '../../shared/api/generated';

import './ServicesPage.css';

const svcSchema = z.object({
  name: z.string().min(1),
  price_rub: z.string().regex(/^\d+(\.\d{1,2})?$/, 'Цена: число'),
});

export default function ServicesPage() {
  const role = useAuthStore(s => s.role);
  const isAdmin = role === 'admin';
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const pageSize = 20;
  const [nameSearch, setNameSearch] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Schemas.ServiceResponse | null>(null);
  const [pendingDelete, setPendingDelete] = useState<Schemas.ServiceResponse | null>(null);
  const [form] = Form.useForm();

  const { data: list, isLoading } = useQuery({
    queryKey: ['services', page, pageSize, nameSearch],
    queryFn: async () =>
      api.get('/api/services/', {
        query: {
          page,
          page_size: pageSize,
          sort_by: 'name',
          sort_order: 'asc',
          name_search: nameSearch || null,
        },
      }),
  });

  const createMut = useMutation({
    mutationFn: (body: Schemas.ServiceCreate) => api.post('/api/services/', { body }),
    onSuccess: () => {
      message.success('Услуга добавлена');
      queryClient.invalidateQueries({ queryKey: ['services'] });
      setModalOpen(false);
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка')),
  });

  const updateMut = useMutation({
    mutationFn: ({ id, body }: { id: string; body: Schemas.ServiceUpdate }) =>
      api.patch('/api/services/{service_id}/', { path: { service_id: id }, body }),
    onSuccess: () => {
      message.success('Сохранено');
      queryClient.invalidateQueries({ queryKey: ['services'] });
      setModalOpen(false);
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка')),
  });

  const deleteMut = useMutation({
    mutationFn: (id: string) =>
      api.delete('/api/services/{service_id}/', { path: { service_id: id } }),
    onSuccess: () => {
      message.success('Удалено');
      queryClient.invalidateQueries({ queryKey: ['services'] });
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка удаления')),
  });

  const openEdit = useCallback(
    (s: Schemas.ServiceResponse) => {
      setEditing(s);
      form.setFieldsValue({
        name: s.name,
        price_rub: String(s.price_rub),
      });
      setModalOpen(true);
    },
    [form]
  );

  const confirmDelete = useCallback((s: Schemas.ServiceResponse) => {
    setPendingDelete(s);
  }, []);

  const onModalOk = async () => {
    const v = await form.validateFields();
    const parsed = svcSchema.safeParse(v);
    if (!parsed.success) {
      message.error('Проверьте форму');
      return;
    }
    const body = { name: parsed.data.name, price_rub: parsed.data.price_rub };
    if (editing) {
      updateMut.mutate({ id: editing.id, body });
    } else {
      createMut.mutate(body);
    }
  };

  return (
    <Layout title="Услуги (прайс)">
      <div className="services-page">
        <ServicesToolbar
          nameSearch={nameSearch}
          isAdmin={isAdmin}
          onNameSearchChange={setNameSearch}
          onApply={() => {
            setPage(1);
            queryClient.invalidateQueries({ queryKey: ['services'] });
          }}
          onCreate={() => {
            setEditing(null);
            form.resetFields();
            setModalOpen(true);
          }}
        />
        <ServicesTable
          data={list?.items ?? []}
          page={page}
          pageSize={pageSize}
          total={list?.total ?? 0}
          isLoading={isLoading}
          isAdmin={isAdmin}
          onPageChange={setPage}
          onEdit={openEdit}
          onDelete={confirmDelete}
        />
        <ServiceModal
          open={modalOpen}
          title={editing ? 'Услуга' : 'Новая услуга'}
          form={form}
          confirmLoading={createMut.isPending || updateMut.isPending}
          onOk={onModalOk}
          onCancel={() => setModalOpen(false)}
        />
        <ConfirmationModal
          open={pendingDelete !== null}
          title="Удалить услугу?"
          message={pendingDelete?.name ?? ''}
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
