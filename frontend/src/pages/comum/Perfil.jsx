import { useState } from 'react'
import { api } from '../../api'
import { useAuth } from '../../auth'
import { Cabecalho, Erro, ErroCampo } from '../../components/ui'
import { data } from '../../format'

export default function Perfil() {
  const { usuario, setUsuario } = useAuth()
  const [f, setF] = useState({
    nome_completo: usuario.nome_completo, email: usuario.email, telefone: usuario.telefone || '',
    foto_perfil_url: usuario.foto_perfil_url || '',
    consultor: usuario.consultor ? { ...usuario.consultor, cnpj: usuario.consultor.cnpj || '' } : null,
  })
  const [erro, setErro] = useState(null)
  const [ok, setOk] = useState('')
  const [senha, setSenha] = useState({ senha_atual: '', nova_senha: '', confirmacao_senha: '' })
  const [erroSenha, setErroSenha] = useState(null)
  const [okSenha, setOkSenha] = useState('')

  const set = (c) => (e) => setF({ ...f, [c]: e.target.value })
  const setC = (c) => (e) => setF({ ...f, consultor: { ...f.consultor, [c]: e.target.value } })

  async function salvar(e) {
    e.preventDefault()
    setErro(null); setOk('')
    try {
      const corpo = { ...f }
      if (!corpo.consultor) delete corpo.consultor
      setUsuario(await api.patch('/auth/me/', corpo))
      setOk('Dados atualizados com sucesso.')
    } catch (err) { setErro(err) }
  }

  async function trocarSenha(e) {
    e.preventDefault()
    setErroSenha(null); setOkSenha('')
    try {
      await api.post('/auth/alterar-senha/', senha)
      setOkSenha('Senha alterada com sucesso.')
      setSenha({ senha_atual: '', nova_senha: '', confirmacao_senha: '' })
    } catch (err) { setErroSenha(err) }
  }

  return (
    <>
      <Cabecalho titulo="Perfil e Preferências" subtitulo={`Conta de ${usuario.perfil} criada em ${data(usuario.criado_em)}`} />
      <div className="row g-4">
        <div className="col-lg-7">
          <form className="card" onSubmit={salvar}>
            <div className="card-header">Dados pessoais</div>
            <div className="card-body">
              {ok && <div className="alert alert-success py-2">{ok}</div>}
              <Erro erro={erro} />
              <div className="d-flex align-items-center gap-3 mb-3">
                {f.foto_perfil_url
                  ? <img src={f.foto_perfil_url} alt="Foto de perfil" className="rounded-circle" width="72" height="72" style={{ objectFit: 'cover' }} />
                  : <div className="rounded-circle bg-primary text-white d-grid" style={{ width: 72, height: 72, placeItems: 'center', fontSize: 28 }}>{usuario.nome_completo[0]}</div>}
                <div className="flex-grow-1">
                  <label className="form-label small mb-1">URL da foto de perfil</label>
                  <input className="form-control form-control-sm" placeholder="https://..." value={f.foto_perfil_url} onChange={set('foto_perfil_url')} />
                  <ErroCampo erro={erro} campo="foto_perfil_url" />
                </div>
              </div>
              <div className="row g-3">
                <div className="col-12">
                  <label className="form-label">Nome completo</label>
                  <input className="form-control" maxLength={150} value={f.nome_completo} onChange={set('nome_completo')} />
                </div>
                <div className="col-md-6">
                  <label className="form-label">E-mail</label>
                  <input type="email" className="form-control" value={f.email} onChange={set('email')} />
                  <ErroCampo erro={erro} campo="email" />
                </div>
                <div className="col-md-6">
                  <label className="form-label">Telefone</label>
                  <input className="form-control" value={f.telefone} onChange={set('telefone')} />
                  <ErroCampo erro={erro} campo="telefone" />
                </div>
                <div className="col-md-6">
                  <label className="form-label">CPF</label>
                  <input className="form-control" value={usuario.cpf || ''} disabled />
                </div>
                {f.consultor && (
                  <>
                    <div className="col-md-6">
                      <label className="form-label">Registro profissional</label>
                      <input className="form-control" value={f.consultor.registro_profissional} onChange={setC('registro_profissional')} />
                    </div>
                    <div className="col-md-6">
                      <label className="form-label">CNPJ</label>
                      <input className="form-control" value={f.consultor.cnpj} onChange={setC('cnpj')} />
                    </div>
                    <div className="col-md-6">
                      <label className="form-label">Valor mensal (R$)</label>
                      <input type="number" min="0" step="0.01" className="form-control" value={f.consultor.valor_mensal} onChange={setC('valor_mensal')} />
                    </div>
                    <div className="col-12">
                      <label className="form-label">Especialidade</label>
                      <input className="form-control" value={f.consultor.especialidade} onChange={setC('especialidade')} />
                    </div>
                    <div className="col-12">
                      <label className="form-label">Apresentação (exibida aos clientes)</label>
                      <textarea className="form-control" rows={3} maxLength={500} value={f.consultor.biografia} onChange={setC('biografia')} />
                    </div>
                  </>
                )}
              </div>
            </div>
            <div className="card-footer bg-transparent text-end">
              <button className="btn btn-primary"><i className="bi bi-check2 me-1" />Salvar alterações</button>
            </div>
          </form>
        </div>
        <div className="col-lg-5">
          <form className="card" onSubmit={trocarSenha}>
            <div className="card-header">Alterar senha</div>
            <div className="card-body">
              {okSenha && <div className="alert alert-success py-2">{okSenha}</div>}
              <Erro erro={erroSenha} />
              {[['senha_atual', 'Senha atual'], ['nova_senha', 'Nova senha'], ['confirmacao_senha', 'Confirmação da nova senha']].map(([c, r]) => (
                <div className="mb-3" key={c}>
                  <label className="form-label">{r}</label>
                  <input type="password" className="form-control" value={senha[c]} onChange={(e) => setSenha({ ...senha, [c]: e.target.value })} />
                </div>
              ))}
            </div>
            <div className="card-footer bg-transparent text-end">
              <button className="btn btn-outline-primary" disabled={!senha.senha_atual || !senha.nova_senha}>Alterar senha</button>
            </div>
          </form>
        </div>
      </div>
    </>
  )
}
