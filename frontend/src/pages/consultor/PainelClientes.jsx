import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Cabecalho, Carregando, Erro, ScoreBadge, Vazio, useApi } from '../../components/ui'
import { brl, dataHora } from '../../format'

export default function PainelClientes() {
  const { dados, erro, carregando } = useApi('/consultor/clientes/')
  const [busca, setBusca] = useState('')
  const [soAlertas, setSoAlertas] = useState(false)
  const navigate = useNavigate()

  if (carregando && !dados) return <Carregando />
  const lista = (dados || [])
    .filter((c) => c.nome.toLowerCase().includes(busca.toLowerCase()))
    .filter((c) => !soAlertas || c.alertas.length)

  return (
    <>
      <Cabecalho titulo="Painel de Clientes" subtitulo="Clientes sob sua consultoria, com alertas de gastos e engajamento." />
      <Erro erro={erro} />
      <div className="d-flex flex-wrap gap-3 align-items-center mb-3">
        <input className="form-control" style={{ maxWidth: 320 }} placeholder="Buscar cliente..." value={busca} onChange={(e) => setBusca(e.target.value)} />
        <div className="form-check form-switch">
          <input className="form-check-input" type="checkbox" id="soAlertas" checked={soAlertas} onChange={(e) => setSoAlertas(e.target.checked)} />
          <label className="form-check-label" htmlFor="soAlertas">Somente clientes com alerta</label>
        </div>
      </div>
      <div className="card">
        <div className="table-responsive">
          <table className="table table-hover align-middle mb-0">
            <thead>
              <tr><th>Cliente</th><th>Engajamento</th><th>Última interação</th><th className="text-end">Saldo do mês</th><th className="text-center">Score</th><th>Alertas</th><th /></tr>
            </thead>
            <tbody>
              {lista.map((c) => (
                <tr key={c.cliente_id} className={c.gasto_elevado ? 'table-danger' : ''} style={{ cursor: 'pointer' }}
                  onClick={() => navigate(`/consultor/clientes/${c.cliente_id}`)}>
                  <td>
                    <div className="fw-semibold">{c.nome}</div>
                    <div className="small text-muted">{c.email}</div>
                  </td>
                  <td><span className={`badge ${c.status_engajamento === 'Ativo' ? 'text-bg-success' : 'text-bg-secondary'}`}>{c.status_engajamento}</span></td>
                  <td className="small">{dataHora(c.ultima_interacao)}</td>
                  <td className={`text-end ${c.mes_atual.saldo < 0 ? 'text-danger fw-semibold' : ''}`}>{brl(c.mes_atual.saldo)}</td>
                  <td className="text-center"><ScoreBadge score={c.score} /></td>
                  <td>
                    {c.gasto_elevado && <span className="badge text-bg-danger me-1">Gasto elevado</span>}
                    {c.alertas.filter((a) => a.tipo === 'limite_excedido').length > 0 && (
                      <span className="badge text-bg-warning me-1">{c.alertas.filter((a) => a.tipo === 'limite_excedido').length} limite(s) excedido(s)</span>
                    )}
                    {!c.alertas.length && <span className="text-muted small">—</span>}
                  </td>
                  <td className="text-end text-nowrap" onClick={(e) => e.stopPropagation()}>
                    <Link className="btn btn-sm btn-outline-primary me-1 position-relative" to={`/consultor/mensagens/${c.vinculo_id}`} title="Chat">
                      <i className="bi bi-chat-dots" />
                      {c.mensagens_nao_lidas > 0 && <span className="position-absolute top-0 start-100 translate-middle badge rounded-pill text-bg-danger">{c.mensagens_nao_lidas}</span>}
                    </Link>
                    <Link className="btn btn-sm btn-primary" to={`/consultor/clientes/${c.cliente_id}`}>Analisar</Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {dados && !dados.length && <Vazio icone="bi-people">Ainda não há clientes vinculados à sua consultoria.</Vazio>}
          {dados?.length > 0 && !lista.length && <Vazio icone="bi-search">Nenhum cliente corresponde aos filtros.</Vazio>}
        </div>
      </div>
    </>
  )
}
