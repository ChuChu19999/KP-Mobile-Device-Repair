import { useMemo } from 'react';

/** Отображаемое имя до подключения реальной аутентификации. */
const DISPLAY_USERNAME = 'Тест';

interface UseAuthReturn {
  isLoading: boolean;
  isAuthenticated: boolean;
  username: string;
  error: Error | null;
}

export const useAuth = (): UseAuthReturn => {
  return useMemo(
    () => ({
      isLoading: false,
      isAuthenticated: true,
      username: DISPLAY_USERNAME,
      error: null,
    }),
    []
  );
};
