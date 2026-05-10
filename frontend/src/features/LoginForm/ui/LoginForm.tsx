import { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { Form, Input } from 'antd';
import { z } from 'zod';
import { api } from '../../../shared/api/apiClient';
import { isLabEmail } from '../../../shared/lib/emailLab';
import { useAuthStore } from '../../../shared/model/stores/auth-store';
import { AuthFormPanel } from '../../../shared/ui/AuthFormPanel';
import Button from '../../../shared/ui/Button/Button';

const loginSchema = z.object({
  email: z.string().refine(isLabEmail, 'Некорректный email'),
  password: z.string().min(1, 'Введите пароль'),
});

export function LoginForm() {
  const navigate = useNavigate();
  const location = useLocation();
  const from = (location.state as { from?: string } | null)?.from ?? '/';
  const [loading, setLoading] = useState(false);

  const onFinish = async (values: { email: string; password: string }) => {
    const parsed = loginSchema.safeParse(values);
    if (!parsed.success) {
      return;
    }
    setLoading(true);
    try {
      const tokenData = await api.post('/api/auth/login/', {
        body: { email: parsed.data.email.trim().toLowerCase(), password: parsed.data.password },
      });
      useAuthStore.getState().setSession({
        token: tokenData.access_token,
        email: parsed.data.email,
        fullName: '',
        role: 'reception',
      });
      const me = await api.get('/api/user/me/');
      useAuthStore.getState().setSession({
        token: tokenData.access_token,
        email: me.email,
        fullName: me.full_name,
        role: me.role,
      });
      navigate(from, { replace: true });
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthFormPanel
      title="Вход"
      intro={<p>Сервис ремонта мобильных устройств.</p>}
      footer={<Link to="/register">Регистрация (роль приёмщика)</Link>}
    >
      <Form layout="vertical" onFinish={onFinish}>
        <Form.Item
          label="Email"
          name="email"
          rules={[{ required: true, message: 'Укажите email' }]}
        >
          <Input autoComplete="email" placeholder="admin@repair.local" />
        </Form.Item>
        <Form.Item
          label="Пароль"
          name="password"
          rules={[{ required: true, message: 'Введите пароль' }]}
        >
          <Input.Password autoComplete="current-password" />
        </Form.Item>
        <Form.Item>
          <Button type="primary" htmlType="submit" loading={loading} title="Войти" block />
        </Form.Item>
      </Form>
    </AuthFormPanel>
  );
}
