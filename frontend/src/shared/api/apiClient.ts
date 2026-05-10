import { axiosInstance } from '../config/axios';
import { API_URL } from '../config/process';
import { createApiClient } from './generated';
import { TanstackQueryApiClient } from './tanstack.client';
import type { Fetcher } from './generated';

/** Разбор тела ответа: 204/пустое тело и устойчивый status (без сбоя JSON). */
const parseResponseData = async (response: Response): Promise<unknown> => {
  try {
    const status = Number(response.status);
    if (status === 204 || status === 205) {
      return undefined;
    }

    const contentType = response.headers.get('content-type') ?? '';
    if (contentType.startsWith('text/')) {
      return await response.text();
    }

    if (contentType === 'application/octet-stream') {
      return await response.arrayBuffer();
    }

    const text = await response.text();
    if (!text.trim()) {
      return undefined;
    }

    if (
      contentType.includes('application/json') ||
      (contentType.includes('application/') && contentType.includes('json')) ||
      contentType === '*/*'
    ) {
      try {
        return JSON.parse(text) as unknown;
      } catch {
        return undefined;
      }
    }

    return undefined;
  } catch {
    return undefined;
  }
};

/**
 * Fetcher для typed-openapi: выполняет запросы через существующий axios instance
 * (axios instance с baseURL). Конвертирует ответ в Fetch API Response.
 */
const axiosFetcher: Fetcher = {
  parseResponseData,
  fetch: async ({ method, url, urlSearchParams, parameters }) => {
    const fullUrl = urlSearchParams
      ? `${url.toString()}?${urlSearchParams.toString()}`
      : url.toString();

    const response = await axiosInstance.request({
      method: method.toUpperCase(),
      url: fullUrl,
      data: parameters?.body,
      headers: (parameters?.header ?? {}) as Record<string, string>,
    });

    const status = Number(response.status);
    const httpStatus = Number.isFinite(status) ? status : 200;

    const payload =
      typeof response.data === 'object' && response.data !== null
        ? JSON.stringify(response.data)
        : String(response.data ?? '');

    /** 204/205/304 — только null body, иначе браузер: Response with null body status cannot have body */
    const responseBody =
      httpStatus === 204 || httpStatus === 205 || httpStatus === 304 ? null : payload;

    const headers = new Headers();
    if (response.headers && typeof response.headers === 'object') {
      Object.entries(response.headers).forEach(([key, value]) => {
        if (value != null) headers.set(key, String(value));
      });
    }

    return new Response(responseBody, {
      status: httpStatus,
      statusText: response.statusText ?? '',
      headers,
    });
  },
};

export const api = createApiClient(axiosFetcher, API_URL ?? '');
export const tanstackApi = new TanstackQueryApiClient(api);
