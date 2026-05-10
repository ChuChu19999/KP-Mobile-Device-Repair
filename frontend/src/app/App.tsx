import { useEffect, useRef } from 'react';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { App as AntApp, ConfigProvider, message } from 'antd';
import ruRU from 'antd/locale/ru_RU';
import './App.css';
import ClientsPage from '../pages/ClientsPage/ClientsPage';
import DevicesPage from '../pages/DevicesPage/DevicesPage';
import Page404 from '../pages/ErrorPages/Page404/Page404';
import HelpPage from '../pages/HelpPage/HelpPage';
import LoadingPage from '../pages/LoadingPage/LoadingPage';
import LoginPage from '../pages/LoginPage/LoginPage';
import MainPage from '../pages/MainPage/MainPage';
import OrderCreatePage from '../pages/OrderCreatePage/OrderCreatePage';
import OrderDetailPage from '../pages/OrderDetailPage/OrderDetailPage';
import OrdersPage from '../pages/OrdersPage/OrdersPage';
import RegisterPage from '../pages/RegisterPage/RegisterPage';
import { ReloadPage } from '../pages/ReloadPage/ReloadPage';
import ServicesPage from '../pages/ServicesPage/ServicesPage';
import UsersPage from '../pages/UsersPage/UsersPage';
import { BASE_PATH } from '../shared/config/process';
import { useAuth } from '../shared/model/auth';
import { useAxiosInterceptors } from '../shared/model/auth/useAxiosInterceptors';
import AuthGate from '../shared/ui/AuthGate/AuthGate';
import Content from './Content/Content';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30 * 1000,
      gcTime: 5 * 60 * 1000,
      refetchOnWindowFocus: true,
      refetchOnReconnect: true,
      retry: 2,
      retryDelay: attemptIndex => Math.min(1000 * 2 ** attemptIndex, 10000),
    },
  },
});

export default function App() {
  const { isLoading } = useAuth();

  useAxiosInterceptors();

  const messageConfigRef = useRef(false);

  useEffect(() => {
    if (messageConfigRef.current) return;
    messageConfigRef.current = true;

    message.destroy();
    const existingContainers = document.querySelectorAll('.ant-message');
    existingContainers.forEach(container => container.remove());

    message.config({
      top: 20,
      duration: 3,
      maxCount: 3,
      rtl: false,
      getContainer: () => document.body,
    });
  }, []);

  if (isLoading) {
    return (
      <QueryClientProvider client={queryClient}>
        <ConfigProvider locale={ruRU}>
          <AntApp>
            <LoadingPage isLoading={isLoading} />
          </AntApp>
        </ConfigProvider>
      </QueryClientProvider>
    );
  }

  return (
    <QueryClientProvider client={queryClient}>
      <ConfigProvider locale={ruRU}>
        <AntApp>
          <div>
            <BrowserRouter basename={BASE_PATH}>
              <Routes>
                <Route path="/login" element={<LoginPage />} />
                <Route path="/register" element={<RegisterPage />} />
                <Route element={<AuthGate />}>
                  <Route element={<Content />}>
                    <Route index element={<MainPage />} />
                    <Route path="clients" element={<ClientsPage />} />
                    <Route path="devices" element={<DevicesPage />} />
                    <Route path="orders" element={<OrdersPage />} />
                    <Route path="orders/new" element={<OrderCreatePage />} />
                    <Route path="orders/:orderId" element={<OrderDetailPage />} />
                    <Route path="services" element={<ServicesPage />} />
                    <Route path="users" element={<UsersPage />} />
                    <Route path="help" element={<HelpPage />} />
                    <Route path="reload" element={<ReloadPage />} />
                    <Route path="*" element={<Page404 />} />
                  </Route>
                </Route>
              </Routes>
            </BrowserRouter>
          </div>
        </AntApp>
      </ConfigProvider>
    </QueryClientProvider>
  );
}
