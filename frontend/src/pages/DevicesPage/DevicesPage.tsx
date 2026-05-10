import { useCallback, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Form, message } from 'antd';
import { z } from 'zod';
import ConfirmationModal from '../../entities/ConfirmationModal/ui/ConfirmationModal';
import { DeviceModal } from '../../features/Modals/DeviceModal';
import { api } from '../../shared/api/apiClient';
import { extractErrorMessage } from '../../shared/lib/errors/extractErrorMessage';
import { useAuthStore } from '../../shared/model/stores/auth-store';
import Layout from '../../shared/ui/Layout/Layout';
import { DevicesTable } from '../../widgets/DevicesTable';
import { DevicesToolbar } from '../../widgets/DevicesToolbar';
import type { Schemas } from '../../shared/api/generated';

import './DevicesPage.css';

const deviceSchema = z.object({
  client_id: z.string().uuid(),
  manufacturer: z.string().min(1),
  model: z.string().min(1),
  imei_or_serial: z.string().min(1),
  intake_condition: z.string().min(1),
});

export default function DevicesPage() {
  const role = useAuthStore(s => s.role);
  const canEdit = role === 'admin' || role === 'reception';
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const pageSize = 20;
  const [clientId, setClientId] = useState<string | undefined>();
  const [modelSearch, setModelSearch] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Schemas.DeviceResponse | null>(null);
  const [pendingDelete, setPendingDelete] = useState<Schemas.DeviceResponse | null>(null);
  const [form] = Form.useForm();

  const { data: list, isLoading } = useQuery({
    queryKey: ['devices', page, pageSize, clientId, modelSearch],
    queryFn: async () =>
      api.get('/api/devices/', {
        query: {
          page,
          page_size: pageSize,
          sort_by: 'created_at',
          sort_order: 'desc',
          client_id: clientId ?? null,
          model_search: modelSearch || null,
        },
      }),
  });

  const { data: clientsList } = useQuery({
    queryKey: ['clients', 'options'],
    queryFn: async () =>
      api.get('/api/clients/', {
        query: { page: 1, page_size: 100 },
      }),
  });

  const createMut = useMutation({
    mutationFn: (body: Schemas.DeviceCreate) => api.post('/api/devices/', { body }),
    onSuccess: () => {
      message.success('Устройство создано');
      queryClient.invalidateQueries({ queryKey: ['devices'] });
      setModalOpen(false);
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка сохранения')),
  });

  const updateMut = useMutation({
    mutationFn: ({ id, body }: { id: string; body: Schemas.DeviceUpdate }) =>
      api.patch('/api/devices/{device_id}/', { path: { device_id: id }, body }),
    onSuccess: () => {
      message.success('Сохранено');
      queryClient.invalidateQueries({ queryKey: ['devices'] });
      setModalOpen(false);
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка сохранения')),
  });

  const deleteMut = useMutation({
    mutationFn: (id: string) =>
      api.delete('/api/devices/{device_id}/', { path: { device_id: id } }),
    onSuccess: () => {
      message.success('Удалено');
      queryClient.invalidateQueries({ queryKey: ['devices'] });
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка удаления')),
  });

  const clientOptions =
    clientsList?.items.map((c: Schemas.ClientResponse) => ({
      label: `${c.full_name} (${c.phone})`,
      value: c.id,
    })) ?? [];

  const openEdit = useCallback(
    (d: Schemas.DeviceResponse) => {
      setEditing(d);
      form.setFieldsValue({
        client_id: d.client_id,
        manufacturer: d.manufacturer,
        model: d.model,
        imei_or_serial: d.imei_or_serial,
        intake_condition: d.intake_condition,
      });
      setModalOpen(true);
    },
    [form]
  );

  const confirmDelete = useCallback((d: Schemas.DeviceResponse) => {
    setPendingDelete(d);
  }, []);

  const onModalOk = async () => {
    const v = await form.validateFields();
    const parsed = deviceSchema.safeParse(v);
    if (!parsed.success) {
      message.error('Проверьте форму');
      return;
    }
    const body = parsed.data;
    if (editing) {
      const { client_id: _c, ...upd } = body;
      void _c;
      updateMut.mutate({
        id: editing.id,
        body: {
          manufacturer: upd.manufacturer,
          model: upd.model,
          imei_or_serial: upd.imei_or_serial,
          intake_condition: upd.intake_condition,
        },
      });
    } else {
      createMut.mutate(body);
    }
  };

  return (
    <Layout title="Устройства">
      <div className="devices-page">
        <DevicesToolbar
          clientId={clientId}
          modelSearch={modelSearch}
          clientOptions={clientOptions}
          canEdit={canEdit}
          onClientChange={setClientId}
          onModelSearchChange={setModelSearch}
          onApply={() => {
            setPage(1);
            queryClient.invalidateQueries({ queryKey: ['devices'] });
          }}
          onCreate={() => {
            setEditing(null);
            form.resetFields();
            setModalOpen(true);
          }}
        />
        <DevicesTable
          data={list?.items ?? []}
          clients={clientsList?.items}
          page={page}
          pageSize={pageSize}
          total={list?.total ?? 0}
          isLoading={isLoading}
          canEdit={canEdit}
          onPageChange={setPage}
          onEdit={openEdit}
          onDelete={confirmDelete}
        />
        <DeviceModal
          open={modalOpen}
          title={editing ? 'Устройство' : 'Новое устройство'}
          width={640}
          confirmLoading={createMut.isPending || updateMut.isPending}
          form={form}
          clientOptions={clientOptions}
          clientSelectDisabled={Boolean(editing)}
          onOk={onModalOk}
          onCancel={() => setModalOpen(false)}
        />
        <ConfirmationModal
          open={pendingDelete !== null}
          title="Удалить устройство?"
          message={pendingDelete ? `${pendingDelete.manufacturer} ${pendingDelete.model}` : ''}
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
