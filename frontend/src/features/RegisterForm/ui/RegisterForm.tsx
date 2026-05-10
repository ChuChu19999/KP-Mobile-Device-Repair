import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Form, Input } from 'antd';
import { z } from 'zod';
import { api } from '../../../shared/api/apiClient';
import { isLabEmail } from '../../../shared/lib/emailLab';
import { useAuthStore } from '../../../shared/model/stores/auth-store';
import { AuthFormPanel } from '../../../shared/ui/AuthFormPanel';
import Button from '../../../shared/ui/Button/Button';

const registerSchema = z.object({
  email: z.string().refine(isLabEmail, 'Некорректный email'),
  password: z.string().min(8, 'Минимум 8 символов'),
  full_name: z.string().min(1, 'Укажите ФИО'),
});

export function RegisterForm() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  const onFinish = async (values: { email: string; password: string; full_name: string }) => {
    const parsed = registerSchema.safeParse(values);
    if (!parsed.success) {
      return;
    }
    setLoading(true);
    try {
      const tokenData = await api.post('/api/auth/register/', {
        body: {
          email: parsed.data.email.trim().toLowerCase(),
          password: parsed.data.password,
          full_name: parsed.data.full_name,
        },
      });
      useAuthStore.getState().setSession({
        token: tokenData.access_token,
        email: parsed.data.email,
        fullName: parsed.data.full_name,
        role: 'reception',
      });
      const me = await api.get('/api/user/me/');
      useAuthStore.getState().setSession({
        token: tokenData.access_token,
        email: me.email,
        fullName: me.full_name,
        role: me.role,
      });
      navigate('/', { replace: true });
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthFormPanel
      title="Регистрация"
      intro={
        <p>
          Новым пользователям назначается роль приёмщика. Роли мастера и администратора выдаёт
          администратор через раздел «Пользователи».
        </p>
      }
      footer={<Link to="/login">Уже есть аккаунт — войти</Link>}
    >
      <Form layout="vertical" onFinish={onFinish}>
        <Form.Item
          name="full_name"
          label="ФИО"
          rules={[{ required: true, message: 'Укажите ФИО' }]}
        >
          <Input autoComplete="name" />
        </Form.Item>
        <Form.Item
          label="Email"
          name="email"
          rules={[{ required: true, message: 'Укажите email' }]}
        >
          <Input autoComplete="email" placeholder="user@repair.local" />
        </Form.Item>
        <Form.Item
          name="password"
          label="Пароль"
          rules={[{ required: true, message: 'Минимум 8 символов' }]}
        >
          <Input.Password autoComplete="new-password" />
        </Form.Item>
        <Form.Item>
          <Button
            type="primary"
            htmlType="submit"
            loading={loading}
            title="Зарегистрироваться"
            block
          />
        </Form.Item>
      </Form>
    </AuthFormPanel>
  );
}
