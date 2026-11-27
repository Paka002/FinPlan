import { useState } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { rotaInicial, useAuth } from '../auth'
import { APP_NOME } from '../format'

const MENUS = {
  cliente: [
    { to: '/cliente', icone: 'bi-speedometer2', texto: 'Dashboard', end: true },
    { to: '/cliente/extrato', icone: 'bi-list-ul', texto: 'Extrato' },
    { to: '/cliente/metas', icone: 'bi-bullseye', texto: 'Metas' },
    { to: '/cliente/investimentos', icone: 'bi-graph-up-arrow', texto: 'Investimentos' },
    { to: '/cliente/consultoria', icone: 'bi-chat-dots', texto: 'Consultoria' },
  ],
  consultor: [
    { to: '/consultor', icone: 'bi-speedometer2', texto: 'Dashboard', end: true },
    { to: '/consultor/clientes', icone: 'bi-people', texto: 'Clientes' },
    { to: '/consultor/relatorios', icone: 'bi-file-earmark-bar-graph', texto: 'Relatórios' },
  ],
}

export function Marca({ para = '/' }) {
  return (
    <Link className="navbar-brand d-flex align-items-center gap-2 fw-bold" to={para}>
      <img src="/favicon.svg" alt="" width="28" height="28" />
      {APP_NOME}
    </Link>
  )
}

export default function Layout() {
  const { usuario, sair } = useAuth()
  const [aberto, setAberto] = useState(false)
  const navigate = useNavigate()
  const menu = MENUS[usuario?.perfil] || []

  async function logout() {
    await sair()
    navigate('/login')
  }

  return (
    <>
      <nav className="navbar navbar-expand-lg navbar-dark bg-marca sticky-top no-print">
        <div className="container-xl">
          <Marca para={rotaInicial(usuario)} />
          <button className="navbar-toggler" type="button" onClick={() => setAberto(!aberto)} aria-label="Menu">
            <span className="navbar-toggler-icon" />
          </button>
          <div className={`collapse navbar-collapse ${aberto ? 'show' : ''}`}>
            <ul className="navbar-nav me-auto">
              {menu.map((m) => (
                <li className="nav-item" key={m.to}>
                  <NavLink className="nav-link" to={m.to} end={m.end} onClick={() => setAberto(false)}>
                    <i className={`bi ${m.icone} me-1`} />{m.texto}
                  </NavLink>
                </li>
              ))}
            </ul>
            <ul className="navbar-nav align-items-lg-center">
              <li className="nav-item">
                <span className="navbar-text me-3 small d-none d-lg-inline">
                  <span className="badge bg-light text-dark me-2 text-capitalize">{usuario?.perfil}</span>
                  {usuario?.nome_completo}
                </span>
              </li>
              <li className="nav-item">
                <NavLink className="nav-link" to="/perfil" onClick={() => setAberto(false)}>
                  <i className="bi bi-person-circle me-1" />Perfil
                </NavLink>
              </li>
              <li className="nav-item">
                <button className="btn btn-link nav-link" onClick={logout}>
                  <i className="bi bi-box-arrow-right me-1" />Sair
                </button>
              </li>
            </ul>
          </div>
        </div>
      </nav>
      <main className="container-xl py-4">
        <Outlet />
      </main>
    </>
  )
}
