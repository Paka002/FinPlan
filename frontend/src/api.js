// Cliente HTTP da API REST (Django REST Framework).
export const API_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1').replace(/\/$/, '')

const TOKEN_KEY = 'finplan_token'

export function getToken() {
  try { return localStorage.getItem(TOKEN_KEY) } catch { return null }
}
export function setToken(token) {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token)
    else localStorage.removeItem(TOKEN_KEY)
  } catch { /* armazenamento indisponível */ }
}

export class ApiError extends Error {
  constructor(status, data) {
    super(mensagemDeErro(data) || `Erro ${status}`)
    this.status = status
    this.data = data || {}
  }
}

// Converte o formato de erro do DRF em uma mensagem legível.
export function mensagemDeErro(data) {
  if (!data) return ''
  if (typeof data === 'string') return data
  if (data.detail) return data.detail
  if (Array.isArray(data)) return data.join(' ')
  if (data.non_field_errors) return data.non_field_errors.join(' ')
  return Object.values(data).flat().filter((v) => typeof v === 'string').join(' ')
}

let aoExpirar = () => {}
export function onSessaoExpirada(fn) { aoExpirar = fn }

export async function api(caminho, { method = 'GET', body, params } = {}) {
  let url = API_URL + caminho
  if (params) {
    const qs = new URLSearchParams(Object.entries(params).filter(([, v]) => v !== '' && v != null))
    if ([...qs].length) url += '?' + qs
  }
  const headers = { Accept: 'application/json' }
  const token = getToken()
  if (token) headers.Authorization = `Token ${token}`
  if (body !== undefined) headers['Content-Type'] = 'application/json'

  let resp
  try {
    // Timeout de 90 s: no plano gratuito do Render a API pode levar ~1 min para "acordar".
    resp = await fetch(url, {
      method, headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      signal: AbortSignal.timeout(90000),
    })
  } catch (e) {
    const detail = e?.name === 'TimeoutError'
      ? 'O servidor demorou demais para responder. Tente novamente em instantes.'
      : 'Não foi possível conectar ao servidor. Verifique se a API está em execução.'
    throw new ApiError(0, { detail })
  }
  if (resp.status === 204) return null
  const data = await resp.json().catch(() => null)
  if (!resp.ok) {
    if (resp.status === 401 && token) aoExpirar()
    throw new ApiError(resp.status, data)
  }
  return data
}

api.get = (c, params) => api(c, { params })
api.post = (c, body) => api(c, { method: 'POST', body: body ?? {} })
api.put = (c, body) => api(c, { method: 'PUT', body })
api.patch = (c, body) => api(c, { method: 'PATCH', body })
api.del = (c) => api(c, { method: 'DELETE' })
