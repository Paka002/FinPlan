import { Navigate, Route, Routes, useLocation } from 'react-router-dom'
import { rotaInicial, useAuth } from './auth'
import Layout from './components/Layout'
import { Carregando } from './components/ui'

import Cadastro from './pages/comum/Cadastro'
import Home from './pages/comum/Home'
import Login from './pages/comum/Login'
import NaoEncontrado from './pages/comum/NaoEncontrado'
import Perfil from './pages/comum/Perfil'
import RecuperarSenha from './pages/comum/RecuperarSenha'

import Consultoria from './pages/cliente/Consultoria'
import DashboardCliente from './pages/cliente/Dashboard'
import Extrato from './pages/cliente/Extrato'
import Investimentos from './pages/cliente/Investimentos'
import Metas from './pages/cliente/Metas'

import AnalisePerfil from './pages/consultor/AnalisePerfil'
import ChatConsultor from './pages/consultor/ChatConsultor'
import CriadorPlanejamento from './pages/consultor/CriadorPlanejamento'
import DashboardConsultor from './pages/consultor/Dashboard'
import PainelClientes from './pages/consultor/PainelClientes'
import Relatorios from './pages/consultor/Relatorios'

// Protege as rotas: exige login e, opcionalmente, um perfil específico.
// Perfil errado -> tela de bloqueio (tela 16).
function Protegida({ perfil, children }) {
  const { usuario, carregando } = useAuth()
  const location = useLocation()
  if (carregando) return <Carregando />
  if (!usuario) return <Navigate to="/login" replace state={{ de: location.pathname }} />
  if (perfil && usuario.perfil !== perfil) return <NaoEncontrado bloqueio />
  return children
}

function SomenteVisitante({ children }) {
  const { usuario, carregando } = useAuth()
  if (carregando) return <Carregando />
  if (usuario) return <Navigate to={rotaInicial(usuario)} replace />
  return children
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<SomenteVisitante><Login /></SomenteVisitante>} />
      <Route path="/cadastro" element={<SomenteVisitante><Cadastro /></SomenteVisitante>} />
      <Route path="/recuperar-senha" element={<RecuperarSenha />} />

      <Route element={<Protegida><Layout /></Protegida>}>
        <Route path="/perfil" element={<Perfil />} />

        <Route path="/cliente" element={<Protegida perfil="cliente"><DashboardCliente /></Protegida>} />
        <Route path="/cliente/extrato" element={<Protegida perfil="cliente"><Extrato /></Protegida>} />
        <Route path="/cliente/metas" element={<Protegida perfil="cliente"><Metas /></Protegida>} />
        <Route path="/cliente/investimentos" element={<Protegida perfil="cliente"><Investimentos /></Protegida>} />
        <Route path="/cliente/consultoria" element={<Protegida perfil="cliente"><Consultoria /></Protegida>} />

        <Route path="/consultor" element={<Protegida perfil="consultor"><DashboardConsultor /></Protegida>} />
        <Route path="/consultor/clientes" element={<Protegida perfil="consultor"><PainelClientes /></Protegida>} />
        <Route path="/consultor/clientes/:clienteId" element={<Protegida perfil="consultor"><AnalisePerfil /></Protegida>} />
        <Route path="/consultor/clientes/:clienteId/planejamento" element={<Protegida perfil="consultor"><CriadorPlanejamento /></Protegida>} />
        <Route path="/consultor/relatorios" element={<Protegida perfil="consultor"><Relatorios /></Protegida>} />
        <Route path="/consultor/relatorios/:clienteId" element={<Protegida perfil="consultor"><Relatorios /></Protegida>} />
        <Route path="/consultor/mensagens/:vinculoId" element={<Protegida perfil="consultor"><ChatConsultor /></Protegida>} />
      </Route>

      <Route path="*" element={<NaoEncontrado />} />
    </Routes>
  )
}
