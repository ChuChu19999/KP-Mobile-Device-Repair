import { useState } from 'react';
import { Outlet, useNavigate } from 'react-router-dom';
import { useQueryClient } from '@tanstack/react-query';
import { useAuthStore } from '../../shared/model/stores/auth-store';
import { SideBar } from '../../widgets/SideBar';
import './Content.css';

const Content = () => {
  const fullName = useAuthStore(s => s.fullName);
  const role = useAuthStore(s => s.role);
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [minimize, setMinimize] = useState(false);

  const handleLogout = () => {
    useAuthStore.getState().logout();
    queryClient.clear();
    navigate('/login', { replace: true });
  };

  return (
    <div className="content-wrapper">
      <SideBar
        username={fullName || ''}
        userRole={role}
        onLogout={handleLogout}
        onMinimizeChange={setMinimize}
      />
      <Outlet context={{ minimize, role }} />
    </div>
  );
};

export default Content;
