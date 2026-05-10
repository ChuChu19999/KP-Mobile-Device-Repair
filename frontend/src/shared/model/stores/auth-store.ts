import { create } from 'zustand';
import { createJSONStorage, persist } from 'zustand/middleware';

export type UserRole = 'admin' | 'master' | 'reception';

interface SessionPayload {
  token: string;
  email: string;
  fullName: string;
  role: UserRole;
}

interface AuthStore {
  token: string | null;
  email: string | null;
  fullName: string | null;
  role: UserRole | null;
  setSession: (payload: SessionPayload) => void;
  logout: () => void;
}

const emptySession = {
  token: null as string | null,
  email: null as string | null,
  fullName: null as string | null,
  role: null as UserRole | null,
};

export const useAuthStore = create<AuthStore>()(
  persist(
    set => ({
      ...emptySession,
      setSession: payload =>
        set({
          token: payload.token,
          email: payload.email,
          fullName: payload.fullName,
          role: payload.role,
        }),
      logout: () => set(emptySession),
    }),
    {
      name: 'repair-service-auth',
      storage: createJSONStorage(() => localStorage),
      partialize: state => ({
        token: state.token,
        email: state.email,
        fullName: state.fullName,
        role: state.role,
      }),
    }
  )
);
