import { useEffect } from 'react';
import { axiosInstance } from '../../config/axios';
import { useAuthStore } from '../stores/auth-store';

/**
 * Токен берём из getState() внутри интерсептора, а не из замыкания React —
 * иначе сразу после setSession запросы (например GET /api/user/me/) уходят без Bearer до следующего рендера.
 */
export const useAxiosInterceptors = (): void => {
  useEffect(() => {
    const id = axiosInstance.interceptors.request.use(config => {
      const next = { ...config };
      next.headers = next.headers ?? {};
      const token = useAuthStore.getState().token;
      if (token) {
        next.headers.Authorization = `Bearer ${token}`;
      } else {
        delete next.headers.Authorization;
      }
      return next;
    });
    return () => axiosInstance.interceptors.request.eject(id);
  }, []);
};
