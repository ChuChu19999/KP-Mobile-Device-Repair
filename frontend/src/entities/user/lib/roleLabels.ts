import type { UserRole } from '../../../shared/model/stores/auth-store';

/** Подписи ролей пользователя для таблиц и форм. */
export const USER_ROLE_LABELS: Record<UserRole, string> = {
  admin: 'Администратор',
  master: 'Мастер',
  reception: 'Приёмщик',
};
