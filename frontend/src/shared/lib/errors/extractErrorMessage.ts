import { AxiosError } from 'axios';

import { TypedStatusError } from '../../api/generated';

function detailFromPayload(data: unknown): string | null {
  if (!data || typeof data !== 'object') {
    return null;
  }
  const payload = data as Record<string, unknown>;
  const detail = payload.detail;

  if (typeof detail === 'string') {
    return detail;
  }

  if (Array.isArray(detail)) {
    const firstError = detail[0] as { msg?: string } | string | undefined;
    if (firstError && typeof firstError === 'object' && typeof firstError.msg === 'string') {
      return firstError.msg;
    }
    if (typeof firstError === 'string') {
      return firstError;
    }
  }

  const msg = payload.message;
  if (typeof msg === 'string') {
    return msg;
  }

  return null;
}

/**
 * Извлекает детальное сообщение об ошибке из ответа сервера
 * @param error - ошибка (обычно AxiosError)
 * @param defaultMessage - сообщение по умолчанию, если не удалось извлечь
 * @returns детальное сообщение об ошибке
 */
export const extractErrorMessage = (error: unknown, defaultMessage: string): string => {
  if (error instanceof TypedStatusError) {
    const fromData = detailFromPayload(error.response?.data);
    if (fromData) {
      return fromData;
    }
    if (typeof error.message === 'string' && error.message.length > 0) {
      return error.message;
    }
  }

  if (error instanceof AxiosError && error.response?.data) {
    const fromData = detailFromPayload(error.response.data);
    if (fromData) {
      return fromData;
    }
  }

  if (error instanceof Error && error.message && !(error instanceof AxiosError)) {
    return error.message;
  }

  return defaultMessage;
};
