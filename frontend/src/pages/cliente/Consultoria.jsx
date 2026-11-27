import { useState } from 'react'
import { api } from '../../api'
import Chat from '../../components/Chat'
import { Cabecalho, Carregando, Erro, Vazio, useApi } from '../../components/ui'
import { brl, data } from '../../format'

// Tela 10 (Chat com Consultor). Sem vínculo, mostra os consultores
// disponíveis para contratação (VIN001).
function EscolherConsultor({ aoSolicitar }) {
  const { dados, erro, carregando } = useApi('/consultores/')
  const [busca, setBusca] = useState('')
  const [enviando, setEnviando] = useState(null)
  const [erroSol, setErroSol] = useState(null)

  async function solicitar(c) {
    if (!window.confirm(`Solicitar consultoria a ${c.nome} por ${brl(c.valor_mensal)}/mês?`)) return
    setEnviando(c.id)
    try { await api.post('/vinculos/', { consultor: c.id }); aoSolicitar() } catch (e) { setErroSol(e) } finally { setEnviando(null) }
  }

  if (carregando) return <Carregando />
  const lista = (dados || []).filter((c) => (c.nome + c.especialidade).toLowerCase().includes(busca.toLowerCase()))
  return (
    <>
      <div className="alert alert-light border">
        <i className="bi bi-info-circle me-2" />Você ainda não tem um consultor. Escolha um especialista abaixo; após o aceite,
        ele poderá ver seus dados financeiros, conversar com você e enviar planejamentos.
      </div>
      <Erro erro={erro || erroSol} />
      <input className="form-control mb-3" placeholder="Buscar por nome ou especialidade..." value={busca} onChange={(e) => setBusca(e.target.value)} />
      <div className="row g-3">
        {lista.map((c) => (
          <div className="col-md-6 col-xl-4" key={c.id}>
            <div className="card h-100">
              <div className="card-body">
                <div className="d-flex align-items-center gap-3 mb-2">
                  <div className="rounded-circle bg-primary text-white d-grid fw-bold" style={{ width: 48, height: 48, placeItems: 'center' }}>{c.nome[0]}</div>
                  <div>
                    <div className="fw-semibold">{c.nome}</div>
                    <div className="small text-muted">{c.registro_profissional}</div>
                  </div>
                </div>
                <div className="small mb-2"><i className="bi bi-award me-1 text-primary" />{c.especialidade || 'Consultoria financeira'}</div>
                {c.biografia && <p className="small text-muted">{c.biografia}</p>}
                <div className="small text-muted"><i className="bi bi-people me-1" />{c.clientes_ativos} cliente(s) ativo(s)</div>
              </div>
              <div className="card-footer bg-transparent d-flex justify-content-between align-items-center">
                <span className="fw-semibold">{brl(c.valor_mensal)}<span className="small text-muted">/mês</span></span>
                <button className="btn btn-sm btn-primary" disabled={enviando === c.id} onClick={() => solicitar(c)}>Solicitar consultoria</button>
              </div>
            </div>
          </div>
        ))}
      </div>
      {!lista.length && <Vazio>Nenhum consultor encontrado.</Vazio>}
    </>
  )
}

function Historico({ vinculoId }) {
  const { dados } = useApi(`/vinculos/${vinculoId}/planejamentos/`)
  if (!dados?.length) return <div className="small text-muted">Nenhum planejamento recebido ainda.</div>
  return (
    <ul className="list-group list-group-flush">
      {dados.map((p) => (
        <li key={p.id} className="list-group-item px-0">
          <div className="d-flex justify-content-between">
            <strong>Versão {p.numero_versao}</strong>
            <span className={`badge ${p.status === 'substituido' ? 'text-bg-light' : 'text-bg-success'}`}>{p.status === 'substituido' ? 'substituído' : 'vigente'}</span>
          </div>
          <div className="small text-muted">{data(p.criado_em)} · limite total {brl(p.total_limites)}/mês</div>
        </li>
      ))}
    </ul>
  )
}

export default function Consultoria() {
  const { dados, erro, carregando, recarregar } = useApi('/vinculos/')
  if (carregando && !dados) return <Carregando />
  const vinculo = dados?.find((v) => v.status === 'ativo' || v.status === 'pendente')

  async function encerrar() {
    const msg = vinculo.status === 'pendente' ? 'Cancelar a solicitação?' : `Encerrar a consultoria com ${vinculo.consultor_nome}?`
    if (!window.confirm(msg)) return
    await api.post(`/vinculos/${vinculo.id}/encerrar/`)
    recarregar()
  }

  return (
    <>
      <Cabecalho titulo={vinculo ? 'Chat com Consultor' : 'Encontre um consultor'}
        subtitulo={vinculo ? `Consultoria com ${vinculo.consultor_nome}` : 'Profissionais certificados para ajudar você.'} />
      <Erro erro={erro} />
      {!vinculo && <EscolherConsultor aoSolicitar={recarregar} />}
      {vinculo?.status === 'pendente' && (
        <div className="card">
          <div className="card-body text-center py-5">
            <i className="bi bi-hourglass-split fs-1 text-warning" />
            <h2 className="h5 mt-2">Solicitação enviada</h2>
            <p className="text-muted">Aguardando {vinculo.consultor_nome} aceitar sua solicitação (enviada em {data(vinculo.solicitado_em)}).</p>
            <button className="btn btn-outline-danger btn-sm" onClick={encerrar}>Cancelar solicitação</button>
          </div>
        </div>
      )}
      {vinculo?.status === 'ativo' && (
        <div className="row g-4">
          <div className="col-lg-8"><Chat vinculoId={vinculo.id} /></div>
          <div className="col-lg-4">
            <div className="card mb-3">
              <div className="card-header">Sua consultoria</div>
              <div className="card-body small">
                <div className="fw-semibold fs-6">{vinculo.consultor_nome}</div>
                <div className="text-muted mb-2">{vinculo.consultor_especialidade}</div>
                <div>Desde: {data(vinculo.iniciado_em)}</div>
                <div>Valor: {brl(vinculo.valor_mensal)}/mês</div>
              </div>
              <div className="card-footer bg-transparent">
                <button className="btn btn-sm btn-outline-danger" onClick={encerrar}>Encerrar consultoria</button>
              </div>
            </div>
            <div className="card">
              <div className="card-header">Planejamentos recebidos</div>
              <div className="card-body"><Historico vinculoId={vinculo.id} /></div>
            </div>
          </div>
        </div>
      )}
    </>
  )
}
