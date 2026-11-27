import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { api } from '../../api'
import { Marca } from '../../components/Layout'
import { Erro, ErroCampo } from '../../components/ui'

const VAZIO = {
  nome_completo: '', email: '', cpf: '', telefone: '', senha: '', confirmacao_senha: '',
  registro_profissional: '', cnpj: '', especialidade: '', valor_mensal: '',
}

function mascaraCpf(v) {
  return v.replace(/\D/g, '').slice(0, 11)
    .replace(/(\d{3})(\d)/, '$1.$2').replace(/(\d{3})(\d)/, '$1.$2').replace(/(\d{3})(\d{1,2})$/, '$1-$2')
}

export default function Cadastro() {
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const [perfil, setPerfil] = useState(params.get('perfil') === 'consultor' ? 'consultor' : 'cliente')
  const [f, setF] = useState(VAZIO)
  const [erro, setErro] = useState(null)
  const [enviando, setEnviando] = useState(false)
  const set = (campo) => (e) => setF({ ...f, [campo]: campo === 'cpf' ? mascaraCpf(e.target.value) : e.target.value })
  const invalido = (c) => (erro?.data?.[c] ? 'is-invalid' : '')

  async function enviar(e) {
    e.preventDefault()
    setErro(null)
    if (f.senha !== f.confirmacao_senha) {
      setErro({ message: 'As senhas não conferem.', data: { confirmacao_senha: ['As senhas não conferem.'] } })
      return
    }
    setEnviando(true)
    try {
      const corpo = { ...f, perfil }
      if (perfil === 'cliente') {
        delete corpo.registro_profissional; delete corpo.cnpj; delete corpo.especialidade; delete corpo.valor_mensal
      } else if (!corpo.valor_mensal) delete corpo.valor_mensal
      await api.post('/auth/cadastro/', corpo)
      navigate('/login', { state: { mensagem: 'Cadastro realizado com sucesso! Faça login para continuar.' } })
    } catch (err) {
      setErro(err)
    } finally {
      setEnviando(false)
    }
  }

  return (
    <div className="auth-wrap">
      <div className="auth-card" style={{ maxWidth: 640 }}>
        <div className="text-center mb-3 navbar-dark"><Marca /></div>
        <div className="card shadow-lg">
          <div className="card-body p-4">
            <h1 className="h4 mb-3">Criar conta</h1>
            <div className="row g-2 mb-3">
              {[
                { v: 'cliente', icone: 'bi-wallet2', titulo: 'Gerenciar Finanças', sub: 'Sou cliente' },
                { v: 'consultor', icone: 'bi-person-badge', titulo: 'Prestar Consultoria', sub: 'Sou consultor financeiro' },
              ].map((o) => (
                <div className="col-6" key={o.v}>
                  <div className={`card perfil-opcao h-100 ${perfil === o.v ? 'selecionado' : ''}`} onClick={() => setPerfil(o.v)}
                    role="radio" aria-checked={perfil === o.v} tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && setPerfil(o.v)}>
                    <div className="card-body text-center py-3">
                      <i className={`bi ${o.icone} fs-3 text-primary`} />
                      <div className="fw-semibold">{o.titulo}</div>
                      <div className="small text-muted">{o.sub}</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
            <Erro erro={erro && !Object.keys(erro.data || {}).some((k) => k in VAZIO) ? erro : null} />
            <form onSubmit={enviar} noValidate>
              <div className="row g-3">
                <div className="col-12">
                  <label className="form-label">Nome completo *</label>
                  <input className={`form-control ${invalido('nome_completo')}`} maxLength={150} required value={f.nome_completo} onChange={set('nome_completo')} />
                  <ErroCampo erro={erro} campo="nome_completo" />
                </div>
                <div className="col-md-6">
                  <label className="form-label">E-mail *</label>
                  <input type="email" className={`form-control ${invalido('email')}`} required value={f.email} onChange={set('email')} />
                  <ErroCampo erro={erro} campo="email" />
                </div>
                <div className="col-md-6">
                  <label className="form-label">CPF *</label>
                  <input className={`form-control ${invalido('cpf')}`} inputMode="numeric" placeholder="000.000.000-00" required value={f.cpf} onChange={set('cpf')} />
                  <ErroCampo erro={erro} campo="cpf" />
                </div>
                <div className="col-md-6">
                  <label className="form-label">Senha *</label>
                  <input type="password" className={`form-control ${invalido('senha')}`} required value={f.senha} onChange={set('senha')} />
                  <div className="form-text">Mínimo 8 caracteres, com letras e números.</div>
                  <ErroCampo erro={erro} campo="senha" />
                </div>
                <div className="col-md-6">
                  <label className="form-label">Confirmação de senha *</label>
                  <input type="password" className={`form-control ${invalido('confirmacao_senha')}`} required value={f.confirmacao_senha} onChange={set('confirmacao_senha')} />
                  <ErroCampo erro={erro} campo="confirmacao_senha" />
                </div>
                <div className="col-md-6">
                  <label className="form-label">Telefone (com DDD)</label>
                  <input className={`form-control ${invalido('telefone')}`} inputMode="tel" placeholder="(11) 91234-5678" value={f.telefone} onChange={set('telefone')} />
                  <ErroCampo erro={erro} campo="telefone" />
                </div>
                {perfil === 'consultor' && (
                  <>
                    <div className="col-md-6">
                      <label className="form-label">Registro profissional (CFP, CEA...) *</label>
                      <input className={`form-control ${invalido('registro_profissional')}`} maxLength={30} value={f.registro_profissional} onChange={set('registro_profissional')} />
                      <ErroCampo erro={erro} campo="registro_profissional" />
                    </div>
                    <div className="col-md-6">
                      <label className="form-label">CNPJ (opcional)</label>
                      <input className={`form-control ${invalido('cnpj')}`} inputMode="numeric" value={f.cnpj} onChange={set('cnpj')} />
                      <ErroCampo erro={erro} campo="cnpj" />
                    </div>
                    <div className="col-md-6">
                      <label className="form-label">Valor mensal da consultoria (R$)</label>
                      <input type="number" min="0" step="0.01" className={`form-control ${invalido('valor_mensal')}`} value={f.valor_mensal} onChange={set('valor_mensal')} />
                      <ErroCampo erro={erro} campo="valor_mensal" />
                    </div>
                    <div className="col-12">
                      <label className="form-label">Especialidade</label>
                      <input className="form-control" maxLength={120} placeholder="Ex.: Planejamento de aposentadoria" value={f.especialidade} onChange={set('especialidade')} />
                    </div>
                  </>
                )}
              </div>
              <div className="d-flex gap-2 mt-4">
                <Link to="/" className="btn btn-outline-secondary">Cancelar</Link>
                <button className="btn btn-primary flex-grow-1" disabled={enviando}>
                  {enviando ? <span className="spinner-border spinner-border-sm" /> : 'Cadastrar'}
                </button>
              </div>
            </form>
            <hr />
            <p className="text-center small mb-0">Já tem conta? <Link to="/login">Entrar</Link></p>
          </div>
        </div>
      </div>
    </div>
  )
}
