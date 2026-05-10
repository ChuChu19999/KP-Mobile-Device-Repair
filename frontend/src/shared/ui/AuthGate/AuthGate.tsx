import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../../model/auth/useAuth';
import './AuthGate.css';

export default function AuthGate() {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return null;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }

  return <Outlet />;
}
