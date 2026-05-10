import type { Schemas } from '../../../shared/api/generated';

/** Человекочитаемые названия статусов ремонтной заявки для UI. */
export const REPAIR_STATUS_LABELS: Record<Schemas.RepairStatus, string> = {
  accepted: 'Принят',
  in_diagnostics: 'Диагностика',
  in_repair: 'В ремонте',
  ready: 'Готов',
  issued: 'Выдан',
};

export const REPAIR_STATUS_OPTIONS = Object.entries(REPAIR_STATUS_LABELS).map(([value, label]) => ({
  value: value as Schemas.RepairStatus,
  label,
}));
