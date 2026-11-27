import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../../api'
import { Marca } from '../../components/Layout'
import { Erro } from '../../components/ui'

export default function RecuperarSenha() {
  const [email, setEmail] = useState('')
  const [erro, setErro] = useState(null)
  const [resposta, setResposta] = useState(null)
  const [enviando, setEnviando] = useState(false)

  async function enviar(e) {
    e.preventDefault()
    setEnviando(true)
    setErro(null)
    try {
      setResposta(await api.post('/auth/recuperar-senha/', { email }))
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
            <h1 className="h4 mb-1">Recuperar senha</h1>
            <p className="text-muted small">Informe o e-mail cadastrado. Enviaremos uma senha temporária.</p>
            <Erro erro={erro} />
            {resposta ? (
              <>
                <div className="alert alert-success">{resposta.detail}</div>
                {resposta.senha_temporaria_demo && (
                  <div className="alert alert-info small">
                    <i className="bi bi-info-circle me-1" />
                    <strong>Modo demonstração:</strong> como o projeto não envia e-mails reais, a senha temporária
                    é <code className="fs-6">{resposta.senha_temporaria_demo}</code>. Altere-a depois em Perfil.
                  </div>
                )}
                <Link className="btn btn-primary w-100" to="/login">Ir para o login</Link>
              </>
            ) : (
              <form onSubmit={enviar}>
                <div className="mb-3">
                  <label className="form-label" htmlFor="email">E-mail</label>
                  <input id="email" type="email" className="form-control" required value={email} onChange={(e) => setEmail(e.target.value)} />
                </div>
                <button className="btn btn-primary w-100" disabled={enviando || !email}>
                  {enviando ? <span className="spinner-border spinner-border-sm" /> : 'Enviar'}
                </button>
              </form>
            )}
            <hr />
            <p className="text-center small mb-0"><Link to="/login">Voltar para o login</Link></p>
          </div>
        </div>
      </div>
    </div>
  )
}
