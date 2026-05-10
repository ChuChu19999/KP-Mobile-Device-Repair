import React from 'react';
import {
  BiDevices,
  BiHelpCircle,
  BiHomeAlt2,
  BiReceipt,
  BiShield,
  BiUser,
  BiWrench,
} from 'react-icons/bi';
import ClientsPage from '../pages/ClientsPage/ClientsPage';
import DevicesPage from '../pages/DevicesPage/DevicesPage';
import HelpPage from '../pages/HelpPage/HelpPage';
import MainPage from '../pages/MainPage/MainPage';
import OrdersPage from '../pages/OrdersPage/OrdersPage';
import ServicesPage from '../pages/ServicesPage/ServicesPage';
import UsersPage from '../pages/UsersPage/UsersPage';
import type { UserRole } from '../shared/model/stores/auth-store';

export interface SidebarRouteItem {
  label: string;
  path: string;
  icon: React.ReactElement;
  element: React.ReactElement;
  roles?: UserRole[];
}

export const routersData: SidebarRouteItem[] = [
  {
    label: 'Главная',
    path: '/',
    icon: <BiHomeAlt2 size={20} />,
    element: <MainPage />,
  },
  {
    label: 'Клиенты',
    path: '/clients',
    icon: <BiUser size={20} />,
    element: <ClientsPage />,
  },
  {
    label: 'Устройства',
    path: '/devices',
    icon: <BiDevices size={20} />,
    element: <DevicesPage />,
  },
  {
    label: 'Заявки',
    path: '/orders',
    icon: <BiReceipt size={20} />,
    element: <OrdersPage />,
  },
  {
    label: 'Услуги',
    path: '/services',
    icon: <BiWrench size={20} />,
    element: <ServicesPage />,
  },
  {
    label: 'Пользователи',
    path: '/users',
    icon: <BiShield size={20} />,
    element: <UsersPage />,
    roles: ['admin'],
  },
  {
    label: 'Помощь',
    path: '/help',
    icon: <BiHelpCircle size={20} />,
    element: <HelpPage />,
  },
];
