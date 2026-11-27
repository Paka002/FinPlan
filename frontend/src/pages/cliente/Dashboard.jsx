import { Link } from 'react-router-dom'
import { api } from '../../api'
import { useAuth } from '../../auth'
import { GraficoLinha, GraficoPizza, GraficoReceitasDespesas } from '../../components/Graficos'
import { Alertas, Barra, Cabecalho, Carregando, Erro, Kpi, Vazio, useApi } from '../../components/ui'
import { brl, corScore, data, pct } from '../../format'

export function PainelPlanejamento({ plano, aoMarcarLido }) {
  if (!plano) return null
  return (
    <div className="card h-100">
      <div className="card-header d-flex justify-content-between align-items-center">
        <span><i className="bi bi-clipboard-check me-2" />Planejamento recomendado · v{plano.numero_versao}</span>
        {plano.status === 'enviado'
          ? <span className="badge text-bg-warning">Novo</span>
          : <span className="badge text-bg-light">{plano.status}</span>}
      </div>
      <div className="card-body">
        <p className="small text-muted mb-3">
          Enviado por <strong>{plano.consultor_nome}</strong> em {data(plano.criado_em)}.
          {plano.observacoes && <><br /><em>“{plano.observacoes}”</em></>}
        </p>
        {plano.comparacao.map((c) => (
          <div key={c.categoria_id} className="mb-2">
            <div className="d-flex justify-content-between small">
              <span>{c.categoria}</span>
              <span className={c.excedido ? 'text-danger fw-semibold' : 'text-muted'}>{brl(c.gasto)} / {brl(c.limite)}</span>
            </div>
            <Barra valor={c.percentual} cor={c.excedido ? 'danger' : c.percentual > 80 ? 'warning' : 'success'} />
          </div>
        ))}
      </div>
      {plano.status === 'enviado' && aoMarcarLido && (
        <div className="card-footer bg-transparent text-end">
          <button className="btn btn-sm btn-outline-primary" onClick={aoMarcarLido}><i className="bi bi-check2-all me-1" />Marcar como visualizado</button>
        </div>
      )}
    </div>
  )
}

export default function DashboardCliente() {
  const { usuario } = useAuth()
  const { dados: d, erro, carregando, recarregar } = useApi('/dashboard/cliente/')

  if (carregando && !d) return <Carregando />
  if (erro) return <Erro erro={erro} />

  const semTransacoes = !d.serie_mensal.receitas.some(Boolean) && !d.serie_mensal.despesas.some(Boolean)
  const marcarLido = async () => { await api.post(`/planejamentos/${d.planejamento.id}/visualizar/`); recarregar() }

  return (
    <>
      <Cabecalho titulo={`Olá, ${usuario.nome_completo.split(' ')[0]}!`} subtitulo="Este é o resumo das suas finanças neste mês.">
        <Link to="/cliente/extrato?novo=1" className="btn btn-primary"><i className="bi bi-plus-lg me-1" />Nova transação</Link>
      </Cabecalho>

      {semTransacoes && (
        <div className="alert alert-info">
          <i className="bi bi-lightbulb me-2" />Você ainda não possui transações registradas.{' '}
          <Link to="/cliente/extrato?novo=1">Registre sua primeira transação</Link> para ver seus gráficos.
        </div>
      )}
      <Alertas alertas={d.alertas} />

      <div className="row g-3 mb-4">
        <div className="col-6 col-xl"><Kpi titulo="Receitas do mês" valor={brl(d.mes_atual.receitas)} icone="bi-arrow-down-circle" cor="success" /></div>
        <div className="col-6 col-xl"><Kpi titulo="Despesas do mês" valor={brl(d.mes_atual.despesas)} icone="bi-arrow-up-circle" cor="danger" /></div>
        <div className="col-6 col-xl"><Kpi titulo="Saldo do mês" valor={brl(d.mes_atual.saldo)} icone="bi-wallet2" cor={d.mes_atual.saldo >= 0 ? 'primary' : 'danger'} detalhe={`Acumulado: ${brl(d.saldo_acumulado)}`} /></div>
        <div className="col-6 col-xl"><Kpi titulo="Patrimônio investido" valor={brl(d.investimentos.total_atual)} icone="bi-graph-up-arrow" cor="info" detalhe={`Rentabilidade ${pct(d.investimentos.rentabilidade_pct)}`} /></div>
        <div className="col-6 col-xl">
          <Kpi titulo="Score de saúde financeira" icone="bi-heart-pulse" cor={corScore(d.score?.valor)}
            valor={d.score ? `${d.score.valor} / 1000` : 'Indisponível'} detalhe={d.score ? d.score.faixa : 'Mínimo de 30 dias de histórico'} />
        </div>
      </div>

      <div className="row g-4 mb-4">
        <div className="col-lg-5">
          <div className="card h-100">
            <div className="card-header">Gastos por categoria (mês atual)</div>
            <div className="card-body">
              {d.gastos_por_categoria.length
                ? <GraficoPizza rotulos={d.gastos_por_categoria.map((g) => g.categoria)} valores={d.gastos_por_categoria.map((g) => g.total)} />
                : <Vazio icone="bi-pie-chart">Nenhuma despesa neste mês.</Vazio>}
            </div>
          </div>
        </div>
        <div className="col-lg-7">
          <div className="card h-100">
            <div className="card-header">Receitas × despesas (últimos 6 meses)</div>
            <div className="card-body">
              <GraficoReceitasDespesas rotulos={d.serie_mensal.rotulos} receitas={d.serie_mensal.receitas} despesas={d.serie_mensal.despesas} />
            </div>
          </div>
        </div>
      </div>

      <div className="row g-4">
        <div className="col-lg-7">
          <div className="card mb-4">
            <div className="card-header">Evolução patrimonial (12 meses)</div>
            <div className="card-body">
              <GraficoLinha
                rotulos={d.evolucao_patrimonial.map((p) => p.rotulo)}
                series={[
                  { rotulo: 'Valor de mercado', valores: d.evolucao_patrimonial.map((p) => p.investido) },
                  { rotulo: 'Valor aplicado', valores: d.evolucao_patrimonial.map((p) => p.aplicado), cor: '#94a3b8', tracejado: true },
                ]}
              />
            </div>
          </div>
          <div className="card">
            <div className="card-header d-flex justify-content-between">
              <span>Metas em andamento</span>
              <Link to="/cliente/metas" className="small">Ver todas</Link>
            </div>
            <div className="card-body">
              {d.metas.length ? d.metas.map((m) => (
                <div key={m.id} className="mb-3">
                  <div className="d-flex justify-content-between small">
                    <strong>{m.nome}</strong>
                    <span className="text-muted">{brl(m.valor_acumulado)} de {brl(m.valor_alvo)} · até {data(m.data_limite)}</span>
                  </div>
                  <Barra valor={m.progresso.progresso_pct} />
                </div>
              )) : <Vazio icone="bi-bullseye">Nenhuma meta ativa. <Link to="/cliente/metas">Criar meta</Link></Vazio>}
            </div>
          </div>
        </div>
        <div className="col-lg-5">
          {d.planejamento
            ? <PainelPlanejamento plano={d.planejamento} aoMarcarLido={marcarLido} />
            : (
              <div className="card h-100">
                <div className="card-header"><i className="bi bi-person-badge me-2" />Consultoria</div>
                <div className="card-body">
                  {d.vinculo ? (
                    <p className="mb-2">
                      {d.vinculo.status === 'pendente'
                        ? <>Sua solicitação para <strong>{d.vinculo.consultor_nome}</strong> está aguardando resposta.</>
                        : <>Você é atendido(a) por <strong>{d.vinculo.consultor_nome}</strong>. Ainda não há planejamento enviado.</>}
                    </p>
                  ) : (
                    <p>Você ainda não tem um consultor. Um especialista pode montar um planejamento de gastos personalizado para você.</p>
                  )}
                  <Link to="/cliente/consultoria" className="btn btn-outline-primary btn-sm">
                    {d.vinculo ? 'Abrir consultoria' : 'Encontrar um consultor'}
                  </Link>
                </div>
              </div>
            )}
          {d.vinculo?.status === 'ativo' && (
            <Link to="/cliente/consultoria" className="card mt-3 text-decoration-none">
              <div className="card-body d-flex align-items-center gap-2">
                <i className="bi bi-chat-dots fs-4 text-primary" />
                <span className="flex-grow-1 text-body">Conversar com {d.vinculo.consultor_nome}</span>
                {d.mensagens_nao_lidas > 0 && <span className="badge text-bg-danger">{d.mensagens_nao_lidas} nova(s)</span>}
              </div>
            </Link>
          )}
        </div>
      </div>
    </>
  )
}
