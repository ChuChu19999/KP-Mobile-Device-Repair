import { useMemo, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Form, Typography, message } from 'antd';
import { z } from 'zod';
import ConfirmationModal from '../../entities/ConfirmationModal/ui/ConfirmationModal';
import { OrderLineModal } from '../../features/Modals/OrderLineModal';
import { api } from '../../shared/api/apiClient';
import { extractErrorMessage } from '../../shared/lib/errors/extractErrorMessage';
import { useAuthStore } from '../../shared/model/stores/auth-store';
import Button from '../../shared/ui/Button/Button';
import Layout from '../../shared/ui/Layout/Layout';
import NavigationBar from '../../widgets/NavigationBar/ui/NavigationBar';
import { OrderDetailLinesCard } from '../../widgets/OrderDetailLinesCard';
import { OrderDetailStatusCard } from '../../widgets/OrderDetailStatusCard';
import { OrderDetailSummary } from '../../widgets/OrderDetailSummary';
import type { Schemas } from '../../shared/api/generated';

import './OrderDetailPage.css';

const lineSchema = z.object({
  service_id: z.string().uuid(),
  quantity: z.coerce.number().int().min(1),
  unit_price_rub: z.string().regex(/^\d+(\.\d{1,2})?$/),
});

export default function OrderDetailPage() {
  const { orderId } = useParams<{ orderId: string }>();
  const navigate = useNavigate();
  const role = useAuthStore(s => s.role);
  const canEditOrder = role === 'admin' || role === 'master';
  const queryClient = useQueryClient();
  const [lineModal, setLineModal] = useState(false);
  const [pendingLineDelete, setPendingLineDelete] = useState<string | null>(null);
  const [pendingOrderDelete, setPendingOrderDelete] = useState(false);
  const [statusForm] = Form.useForm();
  const [lineForm] = Form.useForm();

  const { data: order, isLoading } = useQuery({
    queryKey: ['order', orderId],
    enabled: Boolean(orderId),
    queryFn: async () =>
      api.get('/api/repair-orders/{order_id}/', {
        path: { order_id: orderId! },
      }),
  });

  const updateMut = useMutation({
    mutationFn: ({ body }: { body: Schemas.RepairOrderUpdate }) =>
      api.patch('/api/repair-orders/{order_id}/', {
        path: { order_id: orderId! },
        body,
      }),
    onSuccess: () => {
      message.success('Заявка обновлена');
      queryClient.invalidateQueries({ queryKey: ['order', orderId] });
      queryClient.invalidateQueries({ queryKey: ['orders'] });
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка')),
  });

  const addLineMut = useMutation({
    mutationFn: (body: Schemas.OrderLineCreate) =>
      api.post('/api/repair-orders/{order_id}/lines/', {
        path: { order_id: orderId! },
        body,
      }),
    onSuccess: () => {
      message.success('Работа добавлена');
      queryClient.invalidateQueries({ queryKey: ['order', orderId] });
      setLineModal(false);
      lineForm.resetFields();
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка')),
  });

  const deleteLineMut = useMutation({
    mutationFn: ({ lineId }: { lineId: string }) =>
      api.delete('/api/repair-orders/{order_id}/lines/{line_id}/', {
        path: { order_id: orderId!, line_id: lineId },
      }),
    onSuccess: () => {
      message.success('Строка удалена');
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка')),
    onSettled: async () => {
      if (orderId) {
        await queryClient.refetchQueries({ queryKey: ['order', orderId] });
      }
    },
  });

  const deleteOrderMut = useMutation({
    mutationFn: () =>
      api.delete('/api/repair-orders/{order_id}/', {
        path: { order_id: orderId! },
      }),
    onSuccess: () => {
      message.success('Заявка удалена');
      navigate('/orders');
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Ошибка')),
  });

  const { data: servicesList } = useQuery({
    queryKey: ['services', 'options'],
    queryFn: async () =>
      api.get('/api/services/', {
        query: { page: 1, page_size: 100 },
      }),
  });

  const serviceOptions = useMemo(
    () =>
      servicesList?.items.map(s => ({
        label: `${s.name} — ${s.price_rub} ₽`,
        value: s.id,
      })) ?? [],
    [servicesList?.items]
  );

  const onStatusSave = async () => {
    const v = await statusForm.validateFields();
    const problem = typeof v.problem_description === 'string' ? v.problem_description.trim() : '';
    updateMut.mutate({
      body: {
        status: v.status,
        problem_description: problem.length ? problem : null,
      },
    });
  };

  const onAddLine = async () => {
    const v = await lineForm.validateFields();
    const parsed = lineSchema.safeParse(v);
    if (!parsed.success) {
      message.error('Проверьте строку заказа');
      return;
    }
    addLineMut.mutate({
      service_id: parsed.data.service_id,
      quantity: parsed.data.quantity,
      unit_price_rub: parsed.data.unit_price_rub,
    });
  };

  if (!orderId) {
    return null;
  }

  const lines = order?.lines ?? [];

  return (
    <Layout title="Заявка">
      <div className="order-detail-page">
        <NavigationBar
          breadcrumbs={[
            { label: 'Заявки', onClick: () => navigate('/orders') },
            { label: order?.id.slice(0, 8) ?? '…' },
          ]}
        />
        {isLoading || !order ? (
          <Typography.Paragraph>Загрузка…</Typography.Paragraph>
        ) : (
          <>
            <OrderDetailSummary
              clientName={order.client_name}
              clientPhone={order.client_phone}
              deviceModel={order.device_model}
              intakeDate={order.intake_date}
              totalRub={order.total_rub}
            />

            {canEditOrder && (
              <OrderDetailStatusCard
                form={statusForm}
                formKey={order.updated_at}
                initialStatus={order.status}
                initialProblemDescription={order.problem_description ?? ''}
                loading={updateMut.isPending}
                onSave={onStatusSave}
              />
            )}

            {canEditOrder && (
              <OrderDetailLinesCard
                lines={lines}
                onAdd={() => setLineModal(true)}
                onRemoveLine={lineId => setPendingLineDelete(lineId)}
              />
            )}

            {role === 'admin' && (
              <Button danger title="Удалить заявку" onClick={() => setPendingOrderDelete(true)}>
                Удалить заявку
              </Button>
            )}

            <OrderLineModal
              open={lineModal}
              form={lineForm}
              confirmLoading={addLineMut.isPending}
              serviceOptions={serviceOptions}
              services={servicesList?.items ?? []}
              onOk={onAddLine}
              onCancel={() => setLineModal(false)}
            />
            <ConfirmationModal
              open={pendingLineDelete !== null}
              title="Удалить строку?"
              message="Строка будет удалена из заявки."
              confirmText="Удалить"
              confirmDanger
              onCancel={() => setPendingLineDelete(null)}
              onConfirm={() => {
                const id = pendingLineDelete;
                setPendingLineDelete(null);
                if (id) {
                  deleteLineMut.mutate({ lineId: id });
                }
              }}
            />
            <ConfirmationModal
              open={pendingOrderDelete}
              title="Удалить заявку?"
              message="Заявка будет удалена без возможности восстановления."
              confirmText="Удалить"
              confirmDanger
              onCancel={() => setPendingOrderDelete(false)}
              onConfirm={() => {
                setPendingOrderDelete(false);
                deleteOrderMut.mutate();
              }}
            />
          </>
        )}
      </div>
    </Layout>
  );
}
