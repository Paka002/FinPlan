import { Link, useParams } from 'react-router-dom'
import { GraficoBarrasEmpilhadas, GraficoPizza, GraficoReceitasDespesas } from '../../components/Graficos'
import TabelaCruzada from '../../components/TabelaCruzada'
import { Alertas, Barra, Cabecalho, Carregando, Erro, Vazio, useApi } from '../../components/ui'
import { brl, corScore, data, pct } from '../../format'
import { PainelPlanejamento } from '../cliente/Dashboard'

const CORES_HEX = { success: '#16a34a', primary: '#0f766e', warning: '#d97706', danger: '#dc2626', secondary: '#64748b' }

function Score({ score }) {
  if (!score) {
    return <Vazio icone="bi-hourglass">Dados insuficientes para calcular o score (mínimo de 30 dias de transações).</Vazio>
  }
  const cor = CORES_HEX[corScore(score.valor)]
  const grau = (score.valor / 1000) * 360
  return (
    <>
      <div className="score-circulo" style={{ background: `conic-gradient(${cor} ${grau}deg, #e5e7eb 0deg)` }}>
        <div className="bg-white rounded-circle d-grid text-center" style={{ width: 104, height: 104, placeItems: 'center' }}>
          <div><div className="fs-3 fw-bold" style={{ color: cor }}>{score.valor}</div><div className="small text-muted">{score.faixa}</div></div>
        </div>
      </div>
      <ul className="list-unstyled small mt-3 mb-0">
        <li className="d-flex justify-content-between"><span>Poupança ({pct(score.taxa_poupanca_pct)} da renda)</span><strong>{score.componentes.poupanca}/500</strong></li>
        <li className="d-flex justify-content-between"><span>Reserva ({score.reserva_meses} meses de despesas)</span><strong>{score.componentes.reserva}/300</strong></li>
        <li className="d-flex justify-content-between"><span>Disciplina (meses sem déficit)</span><strong>{score.componentes.disciplina}/200</strong></li>
      </ul>
    </>
  )
}

export default function AnalisePerfil() {
  const { clienteId } = useParams()
  const { dados: d, erro, carregando } = useApi(`/consultor/clientes/${clienteId}/analise/`)
  if (carregando && !d) return <Carregando />
  if (erro) return <Erro erro={erro} />

  const despesas = d.tabela.linhas.filter((l) => l.tipo === 'despesa' && l.total)
  return (
    <>
      <Cabecalho titulo={`Análise de Perfil — ${d.cliente.nome}`}
        subtitulo={`${d.cliente.email} · cliente desde ${data(d.cliente.cliente_desde)} · engajamento ${d.status_engajamento}`}>
        <Link className="btn btn-outline-primary" to={`/consultor/mensagens/${d.vinculo_id}`}><i className="bi bi-chat-dots me-1" />Chat</Link>
        <Link className="btn btn-outline-primary" to={`/consultor/relatorios/${d.cliente.id}`}><i className="bi bi-file-earmark-bar-graph me-1" />Relatório</Link>
        <Link className="btn btn-primary" to={`/consultor/clientes/${d.cliente.id}/planejamento`}><i className="bi bi-clipboard-plus me-1" />Criar planejamento</Link>
      </Cabecalho>
      <Alertas alertas={d.alertas} />

      <div className="row g-4 mb-4">
        <div className="col-md-4">
          <div className="card h-100">
            <div className="card-header">Score de saúde financeira</div>
            <div className="card-body"><Score score={d.score} /></div>
          </div>
        </div>
        <div className="col-md-8">
          <div className="card h-100">
            <div className="card-header">Receitas × despesas (12 meses)</div>
            <div className="card-body">
              <GraficoReceitasDespesas rotulos={d.tabela.rotulos} receitas={d.tabela.totais.receitas} despesas={d.tabela.totais.despesas} altura={280} />
            </div>
          </div>
        </div>
      </div>

      <div className="row g-4 mb-4">
        <div className="col-lg-5">
          <div className="card h-100">
            <div className="card-header"><i className="bi bi-lightbulb me-2" />Padrões de consumo identificados</div>
            <ul className="list-group list-group-flush">
              {d.padroes_consumo.map((p, i) => <li className="list-group-item small" key={i}>{p}</li>)}
            </ul>
            {!d.padroes_consumo.length && <Vazio>Sem despesas suficientes para identificar padrões.</Vazio>}
            <div className="card-body border-top">
              <div className="small text-muted mb-1">Mês atual</div>
              <div className="d-flex justify-content-between small"><span>Receitas</span><span className="text-success">{brl(d.mes_atual.receitas)}</span></div>
              <div className="d-flex justify-content-between small"><span>Despesas</span><span className="text-danger">{brl(d.mes_atual.despesas)}</span></div>
              <div className="d-flex justify-content-between small fw-semibold"><span>Saldo</span><span>{brl(d.mes_atual.saldo)}</span></div>
            </div>
          </div>
        </div>
        <div className="col-lg-7">
          <div className="card h-100">
            <div className="card-header">Histórico de gastos por categoria (12 meses)</div>
            <div className="card-body">
              <GraficoBarrasEmpilhadas rotulos={d.tabela.rotulos} series={despesas.map((l) => ({ rotulo: l.categoria, valores: l.valores }))} />
            </div>
          </div>
        </div>
      </div>

      <div className="card mb-4">
        <div className="card-header">Tabela categoria × mês com totalizações</div>
        <TabelaCruzada tabela={d.tabela} />
      </div>

      <div className="row g-4">
        <div className="col-lg-4">
          <div className="card h-100">
            <div className="card-header">Metas ativas</div>
            <div className="card-body">
              {d.metas.map((m) => (
                <div key={m.id} className="mb-3">
                  <div className="d-flex justify-content-between small"><strong>{m.nome}</strong><span>{m.progresso.progresso_pct}%</span></div>
                  <Barra valor={m.progresso.progresso_pct} />
                  <div className="small text-muted">{brl(m.valor_acumulado)} de {brl(m.valor_alvo)} · precisa de {brl(m.progresso.economia_mensal_necessaria)}/mês</div>
                </div>
              ))}
              {!d.metas.length && <Vazio icone="bi-bullseye">Nenhuma meta ativa.</Vazio>}
            </div>
          </div>
        </div>
        <div className="col-lg-4">
          <div className="card h-100">
            <div className="card-header">Investimentos · {brl(d.investimentos.total_atual)} ({pct(d.investimentos.rentabilidade_pct)})</div>
            <div className="card-body">
              {d.investimentos.por_tipo.length
                ? <GraficoPizza rotulos={d.investimentos.por_tipo.map((t) => t.tipo)} valores={d.investimentos.por_tipo.map((t) => t.total)} altura={220} />
                : <Vazio>Sem investimentos.</Vazio>}
            </div>
          </div>
        </div>
        <div className="col-lg-4">
          {d.planejamento
            ? <PainelPlanejamento plano={d.planejamento} />
            : <div className="card h-100"><div className="card-body"><Vazio icone="bi-clipboard">Nenhum planejamento enviado para este cliente.</Vazio></div></div>}
        </div>
      </div>
    </>
  )
}
