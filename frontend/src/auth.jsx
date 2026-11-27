import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api, getToken, onSessaoExpirada, setToken } from './api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null)
  const [carregando, setCarregando] = useState(true)

  const sair = useCallback(async (chamarApi = true) => {
    if (chamarApi && getToken()) {
      try { await api.post('/auth/logout/') } catch { /* ignora */ }
    }
    setToken(null)
    setUsuario(null)
  }, [])

  useEffect(() => {
    onSessaoExpirada(() => sair(false))
    if (!getToken()) { setCarregando(false); return }
    api.get('/auth/me/')
      .then(setUsuario)
      .catch(() => setToken(null))
      .finally(() => setCarregando(false))
  }, [sair])

  async function entrar(email, senha) {
    const r = await api.post('/auth/login/', { email, senha })
    setToken(r.token)
    setUsuario(r.usuario)
    return r.usuario
  }

  return (
    <AuthContext.Provider value={{ usuario, setUsuario, carregando, entrar, sair }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)

export function rotaInicial(usuario) {
  if (!usuario) return '/login'
  if (usuario.perfil === 'consultor') return '/consultor'
  if (usuario.perfil === 'cliente') return '/cliente'
  return '/perfil'
}
