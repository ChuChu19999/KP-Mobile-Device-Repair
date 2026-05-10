export namespace Schemas {
  // <Schemas>
  export type UserRole = 'admin' | 'master' | 'reception';
  export type AdminUserCreate = {
    email: string;
    password: string;
    full_name: string;
    role: UserRole;
  };
  export type ClientCreate = {
    full_name: string;
    phone: string;
    email?: (string | null) | undefined;
    note?: (string | null) | undefined;
  };
  export type ClientResponse = {
    id: string;
    full_name: string;
    phone: string;
    email?: (string | null) | undefined;
    note?: (string | null) | undefined;
    created_at: string;
    updated_at: string;
  };
  export type ClientUpdate = Partial<{
    full_name: string | null;
    phone: string | null;
    email: string | null;
    note: string | null;
  }>;
  export type DeviceCreate = {
    client_id: string;
    manufacturer: string;
    model: string;
    imei_or_serial: string;
    intake_condition: string;
  };
  export type DeviceResponse = {
    id: string;
    client_id: string;
    manufacturer: string;
    model: string;
    imei_or_serial: string;
    intake_condition: string;
    created_at: string;
    updated_at: string;
  };
  export type DeviceUpdate = Partial<{
    manufacturer: string | null;
    model: string | null;
    imei_or_serial: string | null;
    intake_condition: string | null;
  }>;
  export type ValidationError = {
    loc: Array<string | number>;
    msg: string;
    type: string;
    input?: unknown | undefined;
    ctx?: Record<string, unknown> | undefined;
  };
  export type HTTPValidationError = Partial<{ detail: Array<ValidationError> }>;
  export type LoginRequest = { email: string; password: string };
  export type OrderLineCreate = {
    service_id: string;
    quantity: number;
    unit_price_rub: number | string;
  };
  export type OrderLineResponse = {
    id: string;
    order_id: string;
    service_id: string;
    service_name: string;
    quantity: number;
    unit_price_rub: string;
    line_total_rub: string;
    created_at: string;
  };
  export type PaginatedResponse_ClientResponse_ = {
    items: Array<ClientResponse>;
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
  };
  export type PaginatedResponse_DeviceResponse_ = {
    items: Array<DeviceResponse>;
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
  };
  export type RepairStatus = 'accepted' | 'in_diagnostics' | 'in_repair' | 'ready' | 'issued';
  export type RepairOrderResponse = {
    id: string;
    client_id: string;
    device_id: string;
    intake_date: string;
    status: RepairStatus;
    problem_description?: (string | null) | undefined;
    created_at: string;
    updated_at: string;
    client_name?: (string | null) | undefined;
    client_phone?: (string | null) | undefined;
    device_model?: (string | null) | undefined;
  };
  export type PaginatedResponse_RepairOrderResponse_ = {
    items: Array<RepairOrderResponse>;
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
  };
  export type ServiceResponse = {
    id: string;
    name: string;
    price_rub: string;
    created_at: string;
    updated_at: string;
  };
  export type PaginatedResponse_ServiceResponse_ = {
    items: Array<ServiceResponse>;
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
  };
  export type UserResponse = {
    id: string;
    email: string;
    full_name: string;
    role: UserRole;
    is_active: boolean;
    created_at: string;
    updated_at: string;
    last_login_at?: (string | null) | undefined;
  };
  export type PaginatedResponse_UserResponse_ = {
    items: Array<UserResponse>;
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
  };
  export type RegisterRequest = { email: string; password: string; full_name: string };
  export type RepairOrderCreate = {
    client_id: string;
    device_id: string;
    intake_date: string;
    problem_description?: (string | null) | undefined;
  };
  export type RepairOrderDetailResponse = {
    id: string;
    client_id: string;
    device_id: string;
    intake_date: string;
    status: RepairStatus;
    problem_description?: (string | null) | undefined;
    created_at: string;
    updated_at: string;
    client_name?: (string | null) | undefined;
    client_phone?: (string | null) | undefined;
    device_model?: (string | null) | undefined;
    lines?: Array<OrderLineResponse> | undefined;
    total_rub?: string | undefined;
  };
  export type RepairOrderUpdate = Partial<{
    status: RepairStatus | null;
    problem_description: string | null;
  }>;
  export type ServiceCreate = { name: string; price_rub: number | string };
  export type ServiceUpdate = Partial<{ name: string | null; price_rub: number | string | null }>;
  export type TokenResponse = { access_token: string; token_type?: string | undefined };

  // </Schemas>
}

export namespace Endpoints {
  // <Endpoints>

  export type post_Register_api_auth_register__post = {
    method: 'POST';
    path: '/api/auth/register/';
    requestFormat: 'json';
    parameters: {
      body: Schemas.RegisterRequest;
    };
    responses: { 201: Schemas.TokenResponse; 422: Schemas.HTTPValidationError };
  };
  export type post_Login_api_auth_login__post = {
    method: 'POST';
    path: '/api/auth/login/';
    requestFormat: 'json';
    parameters: {
      body: Schemas.LoginRequest;
    };
    responses: { 200: Schemas.TokenResponse; 422: Schemas.HTTPValidationError };
  };
  export type get_Get_me_api_user_me__get = {
    method: 'GET';
    path: '/api/user/me/';
    requestFormat: 'json';
    parameters: never;
    responses: { 200: Schemas.UserResponse };
  };
  export type get_List_users_api_users__get = {
    method: 'GET';
    path: '/api/users/';
    requestFormat: 'json';
    parameters: {
      query: Partial<{
        page: number;
        page_size: number;
        sort_by: string | null;
        sort_order: string | null;
      }>;
    };
    responses: { 200: Schemas.PaginatedResponse_UserResponse_; 422: Schemas.HTTPValidationError };
  };
  export type post_Create_user_api_users__post = {
    method: 'POST';
    path: '/api/users/';
    requestFormat: 'json';
    parameters: {
      body: Schemas.AdminUserCreate;
    };
    responses: { 200: Schemas.UserResponse; 422: Schemas.HTTPValidationError };
  };
  export type get_List_clients_api_clients__get = {
    method: 'GET';
    path: '/api/clients/';
    requestFormat: 'json';
    parameters: {
      query: Partial<{
        page: number;
        page_size: number;
        sort_by: string | null;
        sort_order: string | null;
        search: string | null;
        phone: string | null;
      }>;
    };
    responses: { 200: Schemas.PaginatedResponse_ClientResponse_; 422: Schemas.HTTPValidationError };
  };
  export type post_Create_client_api_clients__post = {
    method: 'POST';
    path: '/api/clients/';
    requestFormat: 'json';
    parameters: {
      body: Schemas.ClientCreate;
    };
    responses: { 200: Schemas.ClientResponse; 422: Schemas.HTTPValidationError };
  };
  export type get_Get_client_api_clients__client_id___get = {
    method: 'GET';
    path: '/api/clients/{client_id}/';
    requestFormat: 'json';
    parameters: {
      path: { client_id: string };
    };
    responses: { 200: Schemas.ClientResponse; 422: Schemas.HTTPValidationError };
  };
  export type patch_Update_client_api_clients__client_id___patch = {
    method: 'PATCH';
    path: '/api/clients/{client_id}/';
    requestFormat: 'json';
    parameters: {
      path: { client_id: string };

      body: Schemas.ClientUpdate;
    };
    responses: { 200: Schemas.ClientResponse; 422: Schemas.HTTPValidationError };
  };
  export type delete_Delete_client_api_clients__client_id___delete = {
    method: 'DELETE';
    path: '/api/clients/{client_id}/';
    requestFormat: 'json';
    parameters: {
      path: { client_id: string };
    };
    responses: { 204: unknown; 422: Schemas.HTTPValidationError };
  };
  export type get_List_devices_api_devices__get = {
    method: 'GET';
    path: '/api/devices/';
    requestFormat: 'json';
    parameters: {
      query: Partial<{
        page: number;
        page_size: number;
        sort_by: string | null;
        sort_order: string | null;
        client_id: string | null;
        model_search: string | null;
      }>;
    };
    responses: { 200: Schemas.PaginatedResponse_DeviceResponse_; 422: Schemas.HTTPValidationError };
  };
  export type post_Create_device_api_devices__post = {
    method: 'POST';
    path: '/api/devices/';
    requestFormat: 'json';
    parameters: {
      body: Schemas.DeviceCreate;
    };
    responses: { 200: Schemas.DeviceResponse; 422: Schemas.HTTPValidationError };
  };
  export type get_Get_device_api_devices__device_id___get = {
    method: 'GET';
    path: '/api/devices/{device_id}/';
    requestFormat: 'json';
    parameters: {
      path: { device_id: string };
    };
    responses: { 200: Schemas.DeviceResponse; 422: Schemas.HTTPValidationError };
  };
  export type patch_Update_device_api_devices__device_id___patch = {
    method: 'PATCH';
    path: '/api/devices/{device_id}/';
    requestFormat: 'json';
    parameters: {
      path: { device_id: string };

      body: Schemas.DeviceUpdate;
    };
    responses: { 200: Schemas.DeviceResponse; 422: Schemas.HTTPValidationError };
  };
  export type delete_Delete_device_api_devices__device_id___delete = {
    method: 'DELETE';
    path: '/api/devices/{device_id}/';
    requestFormat: 'json';
    parameters: {
      path: { device_id: string };
    };
    responses: { 204: unknown; 422: Schemas.HTTPValidationError };
  };
  export type get_List_services_api_services__get = {
    method: 'GET';
    path: '/api/services/';
    requestFormat: 'json';
    parameters: {
      query: Partial<{
        page: number;
        page_size: number;
        sort_by: string | null;
        sort_order: string | null;
        name_search: string | null;
      }>;
    };
    responses: {
      200: Schemas.PaginatedResponse_ServiceResponse_;
      422: Schemas.HTTPValidationError;
    };
  };
  export type post_Create_service_api_services__post = {
    method: 'POST';
    path: '/api/services/';
    requestFormat: 'json';
    parameters: {
      body: Schemas.ServiceCreate;
    };
    responses: { 200: Schemas.ServiceResponse; 422: Schemas.HTTPValidationError };
  };
  export type get_Get_service_api_services__service_id___get = {
    method: 'GET';
    path: '/api/services/{service_id}/';
    requestFormat: 'json';
    parameters: {
      path: { service_id: string };
    };
    responses: { 200: Schemas.ServiceResponse; 422: Schemas.HTTPValidationError };
  };
  export type patch_Update_service_api_services__service_id___patch = {
    method: 'PATCH';
    path: '/api/services/{service_id}/';
    requestFormat: 'json';
    parameters: {
      path: { service_id: string };

      body: Schemas.ServiceUpdate;
    };
    responses: { 200: Schemas.ServiceResponse; 422: Schemas.HTTPValidationError };
  };
  export type delete_Delete_service_api_services__service_id___delete = {
    method: 'DELETE';
    path: '/api/services/{service_id}/';
    requestFormat: 'json';
    parameters: {
      path: { service_id: string };
    };
    responses: { 204: unknown; 422: Schemas.HTTPValidationError };
  };
  export type get_List_orders_api_repair_orders__get = {
    method: 'GET';
    path: '/api/repair-orders/';
    requestFormat: 'json';
    parameters: {
      query: Partial<{
        page: number;
        page_size: number;
        sort_by: string | null;
        sort_order: string | null;
        status: Schemas.RepairStatus | null;
        date_from: string | null;
        date_to: string | null;
        client_search: string | null;
        device_model: string | null;
      }>;
    };
    responses: {
      200: Schemas.PaginatedResponse_RepairOrderResponse_;
      422: Schemas.HTTPValidationError;
    };
  };
  export type post_Create_order_api_repair_orders__post = {
    method: 'POST';
    path: '/api/repair-orders/';
    requestFormat: 'json';
    parameters: {
      body: Schemas.RepairOrderCreate;
    };
    responses: { 200: Schemas.RepairOrderResponse; 422: Schemas.HTTPValidationError };
  };
  export type get_Get_order_detail_api_repair_orders__order_id___get = {
    method: 'GET';
    path: '/api/repair-orders/{order_id}/';
    requestFormat: 'json';
    parameters: {
      path: { order_id: string };
    };
    responses: { 200: Schemas.RepairOrderDetailResponse; 422: Schemas.HTTPValidationError };
  };
  export type patch_Update_order_api_repair_orders__order_id___patch = {
    method: 'PATCH';
    path: '/api/repair-orders/{order_id}/';
    requestFormat: 'json';
    parameters: {
      path: { order_id: string };

      body: Schemas.RepairOrderUpdate;
    };
    responses: { 200: Schemas.RepairOrderResponse; 422: Schemas.HTTPValidationError };
  };
  export type delete_Delete_order_api_repair_orders__order_id___delete = {
    method: 'DELETE';
    path: '/api/repair-orders/{order_id}/';
    requestFormat: 'json';
    parameters: {
      path: { order_id: string };
    };
    responses: { 204: unknown; 422: Schemas.HTTPValidationError };
  };
  export type post_Add_order_line_api_repair_orders__order_id__lines__post = {
    method: 'POST';
    path: '/api/repair-orders/{order_id}/lines/';
    requestFormat: 'json';
    parameters: {
      path: { order_id: string };

      body: Schemas.OrderLineCreate;
    };
    responses: { 200: Schemas.RepairOrderDetailResponse; 422: Schemas.HTTPValidationError };
  };
  export type delete_Delete_order_line_api_repair_orders__order_id__lines__line_id___delete = {
    method: 'DELETE';
    path: '/api/repair-orders/{order_id}/lines/{line_id}/';
    requestFormat: 'json';
    parameters: {
      path: { order_id: string; line_id: string };
    };
    responses: { 204: unknown; 422: Schemas.HTTPValidationError };
  };
  export type get_Root_api__get = {
    method: 'GET';
    path: '/api/';
    requestFormat: 'json';
    parameters: never;
    responses: { 200: unknown };
  };
  export type get_Health_api_health__get = {
    method: 'GET';
    path: '/api/health/';
    requestFormat: 'json';
    parameters: never;
    responses: { 200: unknown };
  };

  // </Endpoints>
}

// <EndpointByMethod>
export type EndpointByMethod = {
  post: {
    '/api/auth/register/': Endpoints.post_Register_api_auth_register__post;
    '/api/auth/login/': Endpoints.post_Login_api_auth_login__post;
    '/api/users/': Endpoints.post_Create_user_api_users__post;
    '/api/clients/': Endpoints.post_Create_client_api_clients__post;
    '/api/devices/': Endpoints.post_Create_device_api_devices__post;
    '/api/services/': Endpoints.post_Create_service_api_services__post;
    '/api/repair-orders/': Endpoints.post_Create_order_api_repair_orders__post;
    '/api/repair-orders/{order_id}/lines/': Endpoints.post_Add_order_line_api_repair_orders__order_id__lines__post;
  };
  get: {
    '/api/user/me/': Endpoints.get_Get_me_api_user_me__get;
    '/api/users/': Endpoints.get_List_users_api_users__get;
    '/api/clients/': Endpoints.get_List_clients_api_clients__get;
    '/api/clients/{client_id}/': Endpoints.get_Get_client_api_clients__client_id___get;
    '/api/devices/': Endpoints.get_List_devices_api_devices__get;
    '/api/devices/{device_id}/': Endpoints.get_Get_device_api_devices__device_id___get;
    '/api/services/': Endpoints.get_List_services_api_services__get;
    '/api/services/{service_id}/': Endpoints.get_Get_service_api_services__service_id___get;
    '/api/repair-orders/': Endpoints.get_List_orders_api_repair_orders__get;
    '/api/repair-orders/{order_id}/': Endpoints.get_Get_order_detail_api_repair_orders__order_id___get;
    '/api/': Endpoints.get_Root_api__get;
    '/api/health/': Endpoints.get_Health_api_health__get;
  };
  patch: {
    '/api/clients/{client_id}/': Endpoints.patch_Update_client_api_clients__client_id___patch;
    '/api/devices/{device_id}/': Endpoints.patch_Update_device_api_devices__device_id___patch;
    '/api/services/{service_id}/': Endpoints.patch_Update_service_api_services__service_id___patch;
    '/api/repair-orders/{order_id}/': Endpoints.patch_Update_order_api_repair_orders__order_id___patch;
  };
  delete: {
    '/api/clients/{client_id}/': Endpoints.delete_Delete_client_api_clients__client_id___delete;
    '/api/devices/{device_id}/': Endpoints.delete_Delete_device_api_devices__device_id___delete;
    '/api/services/{service_id}/': Endpoints.delete_Delete_service_api_services__service_id___delete;
    '/api/repair-orders/{order_id}/': Endpoints.delete_Delete_order_api_repair_orders__order_id___delete;
    '/api/repair-orders/{order_id}/lines/{line_id}/': Endpoints.delete_Delete_order_line_api_repair_orders__order_id__lines__line_id___delete;
  };
};

// </EndpointByMethod>

// <EndpointByMethod.Shorthands>
export type PostEndpoints = EndpointByMethod['post'];
export type GetEndpoints = EndpointByMethod['get'];
export type PatchEndpoints = EndpointByMethod['patch'];
export type DeleteEndpoints = EndpointByMethod['delete'];
// </EndpointByMethod.Shorthands>

// <ApiClientTypes>
export type EndpointParameters = {
  body?: unknown;
  query?: Record<string, unknown>;
  header?: Record<string, unknown>;
  path?: Record<string, unknown>;
};

export type MutationMethod = 'post' | 'put' | 'patch' | 'delete';
export type Method = 'get' | 'head' | 'options' | MutationMethod;

type RequestFormat = 'json' | 'form-data' | 'form-url' | 'binary' | 'text';

export type DefaultEndpoint = {
  parameters?: EndpointParameters | undefined;
  responses?: Record<string, unknown>;
  responseHeaders?: Record<string, unknown>;
};

export type Endpoint<TConfig extends DefaultEndpoint = DefaultEndpoint> = {
  operationId: string;
  method: Method;
  path: string;
  requestFormat: RequestFormat;
  parameters?: TConfig['parameters'];
  meta: {
    alias: string;
    hasParameters: boolean;
    areParametersRequired: boolean;
  };
  responses?: TConfig['responses'];
  responseHeaders?: TConfig['responseHeaders'];
};

export interface Fetcher {
  decodePathParams?: (path: string, pathParams: Record<string, string>) => string;
  encodeSearchParams?: (searchParams: Record<string, unknown> | undefined) => URLSearchParams;
  //
  fetch: (input: {
    method: Method;
    url: URL;
    urlSearchParams?: URLSearchParams | undefined;
    parameters?: EndpointParameters | undefined;
    path: string;
    overrides?: RequestInit;
    throwOnStatusError?: boolean;
  }) => Promise<Response>;
  parseResponseData?: (response: Response) => Promise<unknown>;
}

export const successStatusCodes = [
  200, 201, 202, 203, 204, 205, 206, 207, 208, 226, 300, 301, 302, 303, 304, 305, 306, 307, 308,
] as const;
export type SuccessStatusCode = (typeof successStatusCodes)[number];

export const errorStatusCodes = [
  400, 401, 402, 403, 404, 405, 406, 407, 408, 409, 410, 411, 412, 413, 414, 415, 416, 417, 418,
  421, 422, 423, 424, 425, 426, 428, 429, 431, 451, 500, 501, 502, 503, 504, 505, 506, 507, 508,
  510, 511,
] as const;
export type ErrorStatusCode = (typeof errorStatusCodes)[number];

// Taken from https://github.com/unjs/fetchdts/blob/ec4eaeab5d287116171fc1efd61f4a1ad34e4609/src/fetch.ts#L3
export interface TypedHeaders<
  TypedHeaderValues extends Record<string, string> | unknown,
> extends Omit<Headers, 'append' | 'delete' | 'get' | 'getSetCookie' | 'has' | 'set' | 'forEach'> {
  /** [MDN Reference](https://developer.mozilla.org/docs/Web/API/Headers/append) */
  append: <Name extends Extract<keyof TypedHeaderValues, string> | (string & {})>(
    name: Name,
    value: Lowercase<Name> extends keyof TypedHeaderValues
      ? TypedHeaderValues[Lowercase<Name>]
      : string
  ) => void;
  /** [MDN Reference](https://developer.mozilla.org/docs/Web/API/Headers/delete) */
  delete: <Name extends Extract<keyof TypedHeaderValues, string> | (string & {})>(
    name: Name
  ) => void;
  /** [MDN Reference](https://developer.mozilla.org/docs/Web/API/Headers/get) */
  get: <Name extends Extract<keyof TypedHeaderValues, string> | (string & {})>(
    name: Name
  ) =>
    | (Lowercase<Name> extends keyof TypedHeaderValues
        ? TypedHeaderValues[Lowercase<Name>]
        : string)
    | null;
  /** [MDN Reference](https://developer.mozilla.org/docs/Web/API/Headers/getSetCookie) */
  getSetCookie: () => string[];
  /** [MDN Reference](https://developer.mozilla.org/docs/Web/API/Headers/has) */
  has: <Name extends Extract<keyof TypedHeaderValues, string> | (string & {})>(
    name: Name
  ) => boolean;
  /** [MDN Reference](https://developer.mozilla.org/docs/Web/API/Headers/set) */
  set: <Name extends Extract<keyof TypedHeaderValues, string> | (string & {})>(
    name: Name,
    value: Lowercase<Name> extends keyof TypedHeaderValues
      ? TypedHeaderValues[Lowercase<Name>]
      : string
  ) => void;
  forEach: (
    callbackfn: (
      value: TypedHeaderValues[keyof TypedHeaderValues] | (string & {}),
      key: Extract<keyof TypedHeaderValues, string> | (string & {}),
      parent: TypedHeaders<TypedHeaderValues>
    ) => void,
    thisArg?: any
  ) => void;
}

/** @see https://developer.mozilla.org/en-US/docs/Web/API/Response */
export interface TypedSuccessResponse<TSuccess, TStatusCode, THeaders> extends Omit<
  Response,
  'ok' | 'status' | 'json' | 'headers'
> {
  ok: true;
  status: TStatusCode;
  headers: never extends THeaders ? Headers : TypedHeaders<THeaders>;
  data: TSuccess;
  /** [MDN Reference](https://developer.mozilla.org/en-US/docs/Web/API/Response/json) */
  json: () => Promise<TSuccess>;
}

/** @see https://developer.mozilla.org/en-US/docs/Web/API/Response */
export interface TypedErrorResponse<TData, TStatusCode, THeaders> extends Omit<
  Response,
  'ok' | 'status' | 'json' | 'headers'
> {
  ok: false;
  status: TStatusCode;
  headers: never extends THeaders ? Headers : TypedHeaders<THeaders>;
  data: TData;
  /** [MDN Reference](https://developer.mozilla.org/en-US/docs/Web/API/Response/json) */
  json: () => Promise<TData>;
}

export type TypedApiResponse<
  TAllResponses extends Record<string | number, unknown> = {},
  THeaders = {},
> = {
  [K in keyof TAllResponses]: K extends string
    ? K extends `${infer TStatusCode extends number}`
      ? TStatusCode extends SuccessStatusCode
        ? TypedSuccessResponse<
            TAllResponses[K],
            TStatusCode,
            K extends keyof THeaders ? THeaders[K] : never
          >
        : TypedErrorResponse<
            TAllResponses[K],
            TStatusCode,
            K extends keyof THeaders ? THeaders[K] : never
          >
      : never
    : K extends number
      ? K extends SuccessStatusCode
        ? TypedSuccessResponse<TAllResponses[K], K, K extends keyof THeaders ? THeaders[K] : never>
        : TypedErrorResponse<TAllResponses[K], K, K extends keyof THeaders ? THeaders[K] : never>
      : never;
}[keyof TAllResponses];

export type SafeApiResponse<TEndpoint> = TEndpoint extends { responses: infer TResponses }
  ? TResponses extends Record<string, unknown>
    ? TypedApiResponse<
        TResponses,
        TEndpoint extends { responseHeaders: infer THeaders } ? THeaders : never
      >
    : never
  : never;

export type InferResponseByStatus<TEndpoint, TStatusCode> = Extract<
  SafeApiResponse<TEndpoint>,
  { status: TStatusCode }
>;

type RequiredKeys<T> = {
  [P in keyof T]-?: undefined extends T[P] ? never : P;
}[keyof T];

type MaybeOptionalArg<T> = RequiredKeys<T> extends never ? [config?: T] : [config: T];
type NotNever<T> = [T] extends [never] ? false : true;

// </ApiClientTypes>

// <TypedStatusError>
export class TypedStatusError<TData = unknown> extends Error {
  response: TypedErrorResponse<TData, ErrorStatusCode, unknown>;
  status: number;
  constructor(response: TypedErrorResponse<TData, ErrorStatusCode, unknown>) {
    super(`HTTP ${response.status}: ${response.statusText}`);
    this.name = 'TypedStatusError';
    this.response = response;
    this.status = response.status;
  }
}
// </TypedStatusError>

// <ApiClient>
export class ApiClient {
  baseUrl: string = '';
  successStatusCodes = successStatusCodes;
  errorStatusCodes = errorStatusCodes;

  constructor(public fetcher: Fetcher) {}

  setBaseUrl(baseUrl: string) {
    this.baseUrl = baseUrl;
    return this;
  }

  /**
   * Replace path parameters in URL
   * Supports both OpenAPI format {param} and Express format :param
   */
  defaultDecodePathParams = (url: string, params: Record<string, string>): string => {
    return url
      .replace(/{(\w+)}/g, (_, key: string) => params[key] || `{${key}}`)
      .replace(/:([a-zA-Z0-9_]+)/g, (_, key: string) => params[key] || `:${key}`);
  };

  /** Uses URLSearchParams, skips null/undefined values */
  defaultEncodeSearchParams = (
    queryParams: Record<string, unknown> | undefined
  ): URLSearchParams | undefined => {
    if (!queryParams) return;

    const searchParams = new URLSearchParams();
    Object.entries(queryParams).forEach(([key, value]) => {
      if (value != null) {
        // Skip null/undefined values
        if (Array.isArray(value)) {
          value.forEach(val => val != null && searchParams.append(key, String(val)));
        } else {
          searchParams.append(key, String(value));
        }
      }
    });

    return searchParams;
  };

  defaultParseResponseData = async (response: Response): Promise<unknown> => {
    const contentType = response.headers.get('content-type') ?? '';
    if (contentType.startsWith('text/')) {
      return await response.text();
    }

    if (contentType === 'application/octet-stream') {
      return await response.arrayBuffer();
    }

    if (
      contentType.includes('application/json') ||
      (contentType.includes('application/') && contentType.includes('json')) ||
      contentType === '*/*'
    ) {
      try {
        return await response.json();
      } catch {
        return undefined;
      }
    }

    return;
  };

  // <ApiClient.post>
  post<Path extends keyof PostEndpoints, TEndpoint extends PostEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<
      TEndpoint extends { parameters: infer UParams }
        ? NotNever<UParams> extends true
          ? UParams & {
              overrides?: RequestInit;
              withResponse?: false;
              throwOnStatusError?: boolean;
            }
          : { overrides?: RequestInit; withResponse?: false; throwOnStatusError?: boolean }
        : { overrides?: RequestInit; withResponse?: false; throwOnStatusError?: boolean }
    >
  ): Promise<Extract<InferResponseByStatus<TEndpoint, SuccessStatusCode>, { data: {} }>['data']>;

  post<Path extends keyof PostEndpoints, TEndpoint extends PostEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<
      TEndpoint extends { parameters: infer UParams }
        ? NotNever<UParams> extends true
          ? UParams & { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
          : { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
        : { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
    >
  ): Promise<SafeApiResponse<TEndpoint>>;

  post<Path extends keyof PostEndpoints, _TEndpoint extends PostEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<any>
  ): Promise<any> {
    return this.request('post', path, ...params);
  }
  // </ApiClient.post>

  // <ApiClient.get>
  get<Path extends keyof GetEndpoints, TEndpoint extends GetEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<
      TEndpoint extends { parameters: infer UParams }
        ? NotNever<UParams> extends true
          ? UParams & {
              overrides?: RequestInit;
              withResponse?: false;
              throwOnStatusError?: boolean;
            }
          : { overrides?: RequestInit; withResponse?: false; throwOnStatusError?: boolean }
        : { overrides?: RequestInit; withResponse?: false; throwOnStatusError?: boolean }
    >
  ): Promise<Extract<InferResponseByStatus<TEndpoint, SuccessStatusCode>, { data: {} }>['data']>;

  get<Path extends keyof GetEndpoints, TEndpoint extends GetEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<
      TEndpoint extends { parameters: infer UParams }
        ? NotNever<UParams> extends true
          ? UParams & { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
          : { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
        : { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
    >
  ): Promise<SafeApiResponse<TEndpoint>>;

  get<Path extends keyof GetEndpoints, _TEndpoint extends GetEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<any>
  ): Promise<any> {
    return this.request('get', path, ...params);
  }
  // </ApiClient.get>

  // <ApiClient.patch>
  patch<Path extends keyof PatchEndpoints, TEndpoint extends PatchEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<
      TEndpoint extends { parameters: infer UParams }
        ? NotNever<UParams> extends true
          ? UParams & {
              overrides?: RequestInit;
              withResponse?: false;
              throwOnStatusError?: boolean;
            }
          : { overrides?: RequestInit; withResponse?: false; throwOnStatusError?: boolean }
        : { overrides?: RequestInit; withResponse?: false; throwOnStatusError?: boolean }
    >
  ): Promise<Extract<InferResponseByStatus<TEndpoint, SuccessStatusCode>, { data: {} }>['data']>;

  patch<Path extends keyof PatchEndpoints, TEndpoint extends PatchEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<
      TEndpoint extends { parameters: infer UParams }
        ? NotNever<UParams> extends true
          ? UParams & { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
          : { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
        : { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
    >
  ): Promise<SafeApiResponse<TEndpoint>>;

  patch<Path extends keyof PatchEndpoints, _TEndpoint extends PatchEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<any>
  ): Promise<any> {
    return this.request('patch', path, ...params);
  }
  // </ApiClient.patch>

  // <ApiClient.delete>
  delete<Path extends keyof DeleteEndpoints, TEndpoint extends DeleteEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<
      TEndpoint extends { parameters: infer UParams }
        ? NotNever<UParams> extends true
          ? UParams & {
              overrides?: RequestInit;
              withResponse?: false;
              throwOnStatusError?: boolean;
            }
          : { overrides?: RequestInit; withResponse?: false; throwOnStatusError?: boolean }
        : { overrides?: RequestInit; withResponse?: false; throwOnStatusError?: boolean }
    >
  ): Promise<Extract<InferResponseByStatus<TEndpoint, SuccessStatusCode>, { data: {} }>['data']>;

  delete<Path extends keyof DeleteEndpoints, TEndpoint extends DeleteEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<
      TEndpoint extends { parameters: infer UParams }
        ? NotNever<UParams> extends true
          ? UParams & { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
          : { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
        : { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
    >
  ): Promise<SafeApiResponse<TEndpoint>>;

  delete<Path extends keyof DeleteEndpoints, _TEndpoint extends DeleteEndpoints[Path]>(
    path: Path,
    ...params: MaybeOptionalArg<any>
  ): Promise<any> {
    return this.request('delete', path, ...params);
  }
  // </ApiClient.delete>

  // <ApiClient.request>
  /**
   * Generic request method with full type-safety for any endpoint
   */
  request<
    TMethod extends keyof EndpointByMethod,
    TPath extends keyof EndpointByMethod[TMethod],
    TEndpoint extends EndpointByMethod[TMethod][TPath],
  >(
    method: TMethod,
    path: TPath,
    ...params: MaybeOptionalArg<
      TEndpoint extends { parameters: infer UParams }
        ? NotNever<UParams> extends true
          ? UParams & {
              overrides?: RequestInit;
              withResponse?: false;
              throwOnStatusError?: boolean;
            }
          : { overrides?: RequestInit; withResponse?: false; throwOnStatusError?: boolean }
        : { overrides?: RequestInit; withResponse?: false; throwOnStatusError?: boolean }
    >
  ): Promise<Extract<InferResponseByStatus<TEndpoint, SuccessStatusCode>, { data: {} }>['data']>;

  request<
    TMethod extends keyof EndpointByMethod,
    TPath extends keyof EndpointByMethod[TMethod],
    TEndpoint extends EndpointByMethod[TMethod][TPath],
  >(
    method: TMethod,
    path: TPath,
    ...params: MaybeOptionalArg<
      TEndpoint extends { parameters: infer UParams }
        ? NotNever<UParams> extends true
          ? UParams & { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
          : { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
        : { overrides?: RequestInit; withResponse?: true; throwOnStatusError?: boolean }
    >
  ): Promise<SafeApiResponse<TEndpoint>>;

  request<
    TMethod extends keyof EndpointByMethod,
    TPath extends keyof EndpointByMethod[TMethod],
    TEndpoint extends EndpointByMethod[TMethod][TPath],
  >(method: TMethod, path: TPath, ...params: MaybeOptionalArg<any>): Promise<any> {
    const requestParams = params[0];
    const withResponse = requestParams?.withResponse;
    const {
      withResponse: _,
      throwOnStatusError = withResponse ? false : true,
      overrides,
      ...fetchParams
    } = requestParams || {};

    const parametersToSend: EndpointParameters = {};
    if (requestParams?.body !== undefined) (parametersToSend as any).body = requestParams.body;
    if (requestParams?.query !== undefined) (parametersToSend as any).query = requestParams.query;
    if (requestParams?.header !== undefined)
      (parametersToSend as any).header = requestParams.header;
    if (requestParams?.path !== undefined) (parametersToSend as any).path = requestParams.path;

    const resolvedPath = (this.fetcher.decodePathParams ?? this.defaultDecodePathParams)(
      this.baseUrl + (path as string),
      (parametersToSend.path ?? {}) as Record<string, string>
    );
    const url = new URL(resolvedPath);
    const urlSearchParams = (this.fetcher.encodeSearchParams ?? this.defaultEncodeSearchParams)(
      parametersToSend.query
    );

    const promise = this.fetcher
      .fetch({
        method: method,
        path: path as string,
        url,
        urlSearchParams,
        parameters: Object.keys(fetchParams).length ? fetchParams : undefined,
        overrides,
        throwOnStatusError,
      })
      .then(async response => {
        const data = await (this.fetcher.parseResponseData ?? this.defaultParseResponseData)(
          response
        );
        const typedResponse = Object.assign(response, {
          data: data,
          json: () => Promise.resolve(data),
        }) as SafeApiResponse<TEndpoint>;

        if (throwOnStatusError && errorStatusCodes.includes(response.status as never)) {
          throw new TypedStatusError(typedResponse as never);
        }

        return withResponse ? typedResponse : data;
      });

    return promise as Extract<
      InferResponseByStatus<TEndpoint, SuccessStatusCode>,
      { data: {} }
    >['data'];
  }
  // </ApiClient.request>
}

export function createApiClient(fetcher: Fetcher, baseUrl?: string) {
  return new ApiClient(fetcher).setBaseUrl(baseUrl ?? '');
}

/**
 Example usage:
 const api = createApiClient((method, url, params) =>
   fetch(url, { method, body: JSON.stringify(params) }).then((res) => res.json()),
 );
 api.get("/users").then((users) => console.log(users));
 api.post("/users", { body: { name: "John" } }).then((user) => console.log(user));
 api.put("/users/:id", { path: { id: 1 }, body: { name: "John" } }).then((user) => console.log(user));

 // With error handling
 const result = await api.get("/users/{id}", { path: { id: "123" }, withResponse: true });
 if (result.ok) {
   // Access data directly
   const user = result.data;
   console.log(user);

   // Or use the json() method for compatibility
   const userFromJson = await result.json();
   console.log(userFromJson);
 } else {
   const error = result.data;
   console.error(`Error ${result.status}:`, error);
 }
*/

// </ApiClient>
