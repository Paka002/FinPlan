import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { rotaInicial, useAuth } from '../../auth'
import { Marca } from '../../components/Layout'
import { Erro } from '../../components/ui'

export default function Login() {
  const { entrar } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [email, setEmail] = useState('')
  const [senha, setSenha] = useState('')
  const [erro, setErro] = useState(null)
  const [enviando, setEnviando] = useState(false)
  const sucesso = location.state?.mensagem

  async function enviar(e) {
    e.preventDefault()
    setEnviando(true)
    setErro(null)
    try {
      const u = await entrar(email, senha)
      const destino = location.state?.de
      navigate(destino && destino !== '/login' ? destino : rotaInicial(u), { replace: true })
    } catch (err) {
      setErro(err)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <div className="auth-wrap">
      <div className="auth-card">
        <div className="text-center mb-3 navbar-dark"><Marca /></div>
        <div className="card shadow-lg">
          <div className="card-body p-4">
            <h1 className="h4 mb-1">Entrar</h1>
            <p className="text-muted small">Acesse como Cliente ou Consultor Financeiro.</p>
            {sucesso && <div className="alert alert-success py-2">{sucesso}</div>}
            <Erro erro={erro} />
            <form onSubmit={enviar} noValidate>
              <div className="mb-3">
                <label className="form-label" htmlFor="email">E-mail</label>
                <input id="email" type="email" className="form-control" required autoFocus value={email} onChange={(e) => setEmail(e.target.value)} />
              </div>
              <div className="mb-2">
                <label className="form-label" htmlFor="senha">Senha</label>
                <input id="senha" type="password" className="form-control" required value={senha} onChange={(e) => setSenha(e.target.value)} />
              </div>
              <div className="text-end mb-3">
                <Link to="/recuperar-senha" className="small">Esqueci minha senha</Link>
              </div>
              <button className="btn btn-primary w-100" disabled={enviando || !email || !senha}>
                {enviando ? <span className="spinner-border spinner-border-sm" /> : 'Entrar'}
              </button>
            </form>
            <hr />
            <p className="text-center small mb-0">Ainda não tem conta? <Link to="/cadastro">Cadastre-se</Link></p>
          </div>
        </div>
        <div className="card mt-3 bg-white bg-opacity-75">
          <div className="card-body small py-2">
            <strong>Contas de demonstração</strong> (senha <code>Senha123</code>): cliente <code>joao@demo.com</code>,
            {' '}<code>maria@demo.com</code> · consultora <code>ana@demo.com</code>
          </div>
        </div>
        <p className="text-center mt-3"><Link to="/" className="link-light small">← Voltar para a página inicial</Link></p>
      </div>
    </div>
  )
}
