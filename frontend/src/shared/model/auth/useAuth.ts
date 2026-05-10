import { useEffect, useMemo, useState } from 'react';
import { useAuthStore } from '../stores/auth-store';

interface UseAuthReturn {
  isLoading: boolean;
  isAuthenticated: boolean;
  username: string;
  role: ReturnType<typeof useAuthStore.getState>['role'];
  email: string | null;
}

export const useAuth = (): UseAuthReturn => {
  const token = useAuthStore(s => s.token);
  const fullName = useAuthStore(s => s.fullName);
  const email = useAuthStore(s => s.email);
  const role = useAuthStore(s => s.role);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const id = requestAnimationFrame(() => setIsLoading(false));
    return () => cancelAnimationFrame(id);
  }, []);

  return useMemo(
    () => ({
      isLoading,
      isAuthenticated: Boolean(token),
      username: fullName || email || '',
      role,
      email,
    }),
    [isLoading, token, fullName, email, role]
  );
};
