import Button from '../../../shared/ui/Button/Button';

import './UsersToolbar.css';

export interface UsersToolbarProps {
  onOpenCreate: () => void;
}

export function UsersToolbar({ onOpenCreate }: UsersToolbarProps) {
  return (
    <div className="users-toolbar">
      <Button type="primary" title="Новый пользователь" onClick={onOpenCreate}>
        Новый пользователь
      </Button>
    </div>
  );
}
