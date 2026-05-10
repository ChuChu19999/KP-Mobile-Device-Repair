import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../../shared/api/apiClient';
import { useAuthStore } from '../../shared/model/stores/auth-store';
import Layout from '../../shared/ui/Layout/Layout';
import { OrdersTable } from '../../widgets/OrdersTable';
import { OrdersToolbar } from '../../widgets/OrdersToolbar';
import type { Schemas } from '../../shared/api/generated';

import './OrdersPage.css';

export default function OrdersPage() {
  const navigate = useNavigate();
  const role = useAuthStore(s => s.role);
  const canCreate = role === 'admin' || role === 'reception';
  const [page, setPage] = useState(1);
  const pageSize = 20;
  const [status, setStatus] = useState<Schemas.RepairStatus | undefined>();
  const [dateFrom, setDateFrom] = useState<string | undefined>();
  const [dateTo, setDateTo] = useState<string | undefined>();
  const [clientSearch, setClientSearch] = useState('');
  const [deviceModel, setDeviceModel] = useState('');

  const { data: list, isLoading } = useQuery({
    queryKey: ['orders', page, pageSize, status, dateFrom, dateTo, clientSearch, deviceModel],
    queryFn: async () =>
      api.get('/api/repair-orders/', {
        query: {
          page,
          page_size: pageSize,
          sort_by: 'intake_date',
          sort_order: 'desc',
          status: status ?? null,
          date_from: dateFrom ?? null,
          date_to: dateTo ?? null,
          client_search: clientSearch || null,
          device_model: deviceModel || null,
        },
      }),
  });

  return (
    <Layout title="Заявки на ремонт">
      <div className="orders-page">
        <OrdersToolbar
          status={status}
          clientSearch={clientSearch}
          deviceModel={deviceModel}
          canCreate={canCreate}
          onStatusChange={setStatus}
          onDateFromChange={setDateFrom}
          onDateToChange={setDateTo}
          onClientSearchChange={setClientSearch}
          onDeviceModelChange={setDeviceModel}
          onApply={() => setPage(1)}
          onCreateOrder={() => navigate('/orders/new')}
        />
        <OrdersTable
          data={list?.items ?? []}
          page={page}
          pageSize={pageSize}
          total={list?.total ?? 0}
          isLoading={isLoading}
          onPageChange={setPage}
          onOpenRow={id => navigate(`/orders/${id}`)}
        />
      </div>
    </Layout>
  );
}
