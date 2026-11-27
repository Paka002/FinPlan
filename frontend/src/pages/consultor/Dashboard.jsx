import { Link } from 'react-router-dom'
import { api } from '../../api'
import { useAuth } from '../../auth'
import { GraficoBarras } from '../../components/Graficos'
import { Cabecalho, Carregando, Erro, Kpi, Vazio, useApi } from '../../components/ui'
import { brl, data } from '../../format'

export default function DashboardConsultor() {
  const { usuario } = useAuth()
  const { dados: d, erro, carregando, recarregar } = useApi('/dashboard/consultor/')

  async function responder(v, acao) {
    if (acao === 'recusar' && !window.confirm(`Recusar a solicitação de ${v.cliente_nome}?`)) return
    await api.post(`/vinculos/${v.id}/${acao}/`)
    recarregar()
  }

  if (carregando && !d) return <Carregando />
  if (erro) return <Erro erro={erro} />

  return (
    <>
      <Cabecalho titulo={`Olá, ${usuario.nome_completo.split(' ')[0]}!`} subtitulo="Painel gerencial da sua consultoria.">
        <Link to="/consultor/clientes" className="btn btn-primary"><i className="bi bi-people me-1" />Painel de clientes</Link>
      </Cabecalho>

      <div className="row g-3 mb-4">
        <div className="col-6 col-xl-3"><Kpi titulo="Clientes ativos" valor={d.clientes_ativos} icone="bi-people" detalhe={`${d.novos_clientes_mes} novo(s) este mês`} /></div>
        <div className="col-6 col-xl-3"><Kpi titulo="Faturamento do mês" valor={brl(d.faturamento_mes)} icone="bi-currency-dollar" cor="success" /></div>
        <div className="col-6 col-xl-3"><Kpi titulo="Novos pedidos" valor={d.pedidos_pendentes.length} icone="bi-inbox" cor="warning" /></div>
        <div className="col-6 col-xl-3"><Kpi titulo="Clientes com alerta" valor={d.clientes_com_alerta} icone="bi-exclamation-triangle" cor="danger" /></div>
        <div className="col-6 col-xl-3"><Kpi titulo="Score médio dos clientes" valor={d.score_medio ?? '—'} icone="bi-heart-pulse" cor="info" /></div>
        <div className="col-6 col-xl-3"><Kpi titulo="Clientes engajados (30 dias)" valor={`${d.clientes_engajados} de ${d.clientes_ativos}`} icone="bi-activity" /></div>
        <div className="col-6 col-xl-3"><Kpi titulo="Mensagens não lidas" valor={d.mensagens_nao_lidas} icone="bi-chat-dots" cor="primary" /></div>
        <div className="col-6 col-xl-3"><Kpi titulo="Planejamentos enviados" valor={d.planejamentos_enviados} icone="bi-clipboard-check" cor="secondary" /></div>
      </div>

      <div className="row g-4">
        <div className="col-lg-5">
          <div className="card h-100">
            <div className="card-header">Novos pedidos de consultoria</div>
            <ul className="list-group list-group-flush">
              {d.pedidos_pendentes.map((v) => (
                <li key={v.id} className="list-group-item d-flex align-items-center gap-2">
                  <div className="flex-grow-1">
                    <div className="fw-semibold">{v.cliente_nome}</div>
                    <div className="small text-muted">Solicitado em {data(v.solicitado_em)} · {brl(v.valor_mensal)}/mês</div>
                  </div>
                  <button className="btn btn-sm btn-success" onClick={() => responder(v, 'aceitar')}><i className="bi bi-check-lg" /> Aceitar</button>
                  <button className="btn btn-sm btn-outline-danger" onClick={() => responder(v, 'recusar')}><i className="bi bi-x-lg" /></button>
                </li>
              ))}
            </ul>
            {!d.pedidos_pendentes.length && <Vazio icone="bi-inbox">Nenhum pedido pendente.</Vazio>}
          </div>
        </div>
        <div className="col-lg-7">
          <div className="card mb-4">
            <div className="card-header">Faturamento mensal (últimos 6 meses)</div>
            <div className="card-body">
              <GraficoBarras rotulos={d.faturamento_serie.rotulos} valores={d.faturamento_serie.valores} rotulo="Faturamento" />
            </div>
          </div>
          <div className="card">
            <div className="card-header">Score de saúde financeira por cliente</div>
            <div className="card-body">
              {d.distribuicao_scores.length
                ? <GraficoBarras rotulos={d.distribuicao_scores.map((s) => s.nome.split(' ')[0])} valores={d.distribuicao_scores.map((s) => s.score)}
                    rotulo="Score" moeda={false} max={1000} cor="#2563eb" altura={200} />
                : <Vazio>Sem clientes com score calculado.</Vazio>}
            </div>
          </div>
        </div>
      </div>
    </>
  )
}
