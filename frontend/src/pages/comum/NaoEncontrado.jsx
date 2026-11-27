import { Link } from 'react-router-dom'
import { rotaInicial, useAuth } from '../../auth'

// Tela 16: Erro 404 / Bloqueio de acesso por perfil.
export default function NaoEncontrado({ bloqueio = false }) {
  const { usuario } = useAuth()
  return (
    <div className="container py-5 text-center" style={{ maxWidth: 560 }}>
      <i className={`bi ${bloqueio ? 'bi-shield-lock' : 'bi-signpost-split'} text-primary`} style={{ fontSize: '4rem' }} />
      <h1 className="display-6 fw-bold mt-3">{bloqueio ? 'Acesso restrito' : 'Página não encontrada'}</h1>
      <p className="text-muted">
        {bloqueio
          ? `Esta área é exclusiva para ${usuario?.perfil === 'cliente' ? 'consultores financeiros' : 'clientes'}. Você está conectado como ${usuario?.perfil}.`
          : 'O endereço acessado não existe ou foi removido.'}
      </p>
      <Link to={usuario ? rotaInicial(usuario) : '/'} className="btn btn-primary">
        <i className="bi bi-house me-1" />{usuario ? 'Voltar para minha área' : 'Ir para a página inicial'}
      </Link>
    </div>
  )
}
