import { Navigate } from 'react-router-dom';
import { useAuthStore } from '../../model/stores/auth-store';
import type { UserRole } from '../../model/stores/auth-store';
import './RoleGate.css';

interface RoleGateProps {
  children: React.ReactElement;
  allowed: UserRole[];
  redirectTo?: string;
}

export default function RoleGate({ children, allowed, redirectTo = '/' }: RoleGateProps) {
  const role = useAuthStore(s => s.role);
  if (!role || !allowed.includes(role)) {
    return <Navigate to={redirectTo} replace />;
  }
  return children;
}
