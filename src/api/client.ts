export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
    public fieldErrors: Record<string, string> = {},
    public code?: string,
  ) {
    super(message)
  }
}

let currentUserId: number | null = null

export function setCurrentUserId(id: number | null) {
  currentUserId = id
}

interface ValidationBody {
  detail?: string
  code?: string
  errors?: { field: string | null; message: string }[]
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (currentUserId !== null) headers['X-User-Id'] = String(currentUserId)

  let res: Response
  try {
    res = await fetch(`/api${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(0, 'Cannot reach the server. Is the backend running?')
  }

  if (res.ok) {
    return (res.status === 204 ? undefined : await res.json()) as T
  }

  let data: ValidationBody = {}
  try {
    data = await res.json()
  } catch {}
  const fieldErrors: Record<string, string> = {}
  for (const err of data.errors ?? []) {
    if (err.field && !(err.field in fieldErrors)) fieldErrors[err.field] = err.message
  }
  const message =
    res.status === 502 || res.status === 504
      ? 'Cannot reach the server. Is the backend running?'
      : (data.detail ?? `Request failed (${res.status})`)
  throw new ApiError(res.status, message, fieldErrors, data.code)
}

export const api = {
  get: <T>(path: string) => request<T>('GET', path),
  post: <T>(path: string, body: unknown) => request<T>('POST', path, body),
  put: <T>(path: string, body: unknown) => request<T>('PUT', path, body),
}
