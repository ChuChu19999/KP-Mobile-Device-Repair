import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Button, DatePicker, Form, Input, Select, Typography, message } from 'antd';
import dayjs from 'dayjs';
import { z } from 'zod';
import { api } from '../../../shared/api/apiClient';
import { extractErrorMessage } from '../../../shared/lib/errors/extractErrorMessage';
import NavigationBar from '../../../widgets/NavigationBar/ui/NavigationBar';
import type { Schemas } from '../../../shared/api/generated';

import './OrderCreateForm.css';

const createSchema = z.object({
  client_id: z.string().uuid(),
  device_id: z.string().uuid(),
  intake_date: z.string(),
  problem_description: z.string().optional(),
});

export function OrderCreateForm() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [form] = Form.useForm();
  const [clientId, setClientId] = useState<string | undefined>();

  const { data: clients } = useQuery({
    queryKey: ['clients', 'options'],
    queryFn: async () =>
      api.get('/api/clients/', {
        query: { page: 1, page_size: 100 },
      }),
  });

  const { data: devices } = useQuery({
    queryKey: ['devices', 'by-client', clientId],
    enabled: Boolean(clientId),
    queryFn: async () =>
      api.get('/api/devices/', {
        query: {
          page: 1,
          page_size: 100,
          client_id: clientId ?? null,
        },
      }),
  });

  const createMut = useMutation({
    mutationFn: (body: Schemas.RepairOrderCreate) => api.post('/api/repair-orders/', { body }),
    onSuccess: (res: Schemas.RepairOrderResponse) => {
      message.success('Заявка создана');
      queryClient.invalidateQueries({ queryKey: ['orders'] });
      navigate(`/orders/${res.id}`);
    },
    onError: (e: unknown) => message.error(extractErrorMessage(e, 'Не удалось создать заявку')),
  });

  const clientOpts = useMemo(
    () =>
      clients?.items.map(c => ({
        label: `${c.full_name} (${c.phone})`,
        value: c.id,
      })) ?? [],
    [clients?.items]
  );

  const deviceOpts = useMemo(
    () =>
      devices?.items.map(d => ({
        label: `${d.manufacturer} ${d.model}`,
        value: d.id,
      })) ?? [],
    [devices?.items]
  );

  const onFinish = (values: Record<string, unknown>) => {
    const intake = values.intake_date as dayjs.Dayjs;
    const parsed = createSchema.safeParse({
      client_id: values.client_id,
      device_id: values.device_id,
      intake_date: intake.format('YYYY-MM-DD'),
      problem_description: values.problem_description
        ? String(values.problem_description)
        : undefined,
    });
    if (!parsed.success) {
      message.error('Проверьте форму');
      return;
    }
    createMut.mutate({
      client_id: parsed.data.client_id,
      device_id: parsed.data.device_id,
      intake_date: parsed.data.intake_date,
      problem_description: parsed.data.problem_description ?? null,
    });
  };

  return (
    <div className="order-create-page">
      <NavigationBar
        breadcrumbs={[
          { label: 'Заявки', onClick: () => navigate('/orders') },
          { label: 'Формирование заявки' },
        ]}
      />
      <Typography.Paragraph type="secondary">
        Выберите клиента и устройство. Устройство должно быть привязано к этому клиенту.
      </Typography.Paragraph>
      <Form
        form={form}
        layout="vertical"
        className="order-create-form"
        onFinish={onFinish}
        initialValues={{ intake_date: dayjs() }}
      >
        <Form.Item name="client_id" label="Клиент" rules={[{ required: true }]}>
          <Select
            options={clientOpts}
            showSearch
            optionFilterProp="label"
            onChange={v => {
              setClientId(v);
              form.setFieldValue('device_id', undefined);
            }}
          />
        </Form.Item>
        <Form.Item name="device_id" label="Устройство" rules={[{ required: true }]}>
          <Select options={deviceOpts} disabled={!clientId} showSearch optionFilterProp="label" />
        </Form.Item>
        <Form.Item name="intake_date" label="Дата приёмки" rules={[{ required: true }]}>
          <DatePicker format="DD.MM.YYYY" className="order-create-datepicker" />
        </Form.Item>
        <Form.Item name="problem_description" label="Описание неисправности">
          <Input.TextArea rows={4} />
        </Form.Item>
        <Form.Item>
          <Button type="primary" htmlType="submit" loading={createMut.isPending}>
            Создать заявку
          </Button>
        </Form.Item>
      </Form>
    </div>
  );
}
