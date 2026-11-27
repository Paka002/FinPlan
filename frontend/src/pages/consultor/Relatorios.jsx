import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { api } from '../../api'
import { GraficoLinha, GraficoReceitasDespesas } from '../../components/Graficos'
import TabelaCruzada from '../../components/TabelaCruzada'
import { Cabecalho, Carregando, Erro, useApi } from '../../components/ui'
import { APP_NOME, brl, data, dataHora, hojeISO, inicioMesISO, pct } from '../../format'

// Tela 15 - Central de Relatórios (REL001). A exportação em PDF usa a
// impressão do navegador ("Salvar como PDF") com um CSS próprio de impressão.
export default function Relatorios() {
  const { clienteId } = useParams()
  const navigate = useNavigate()
  const clientes = useApi('/consultor/clientes/')
  const [periodo, setPeriodo] = useState({ inicio: inicioMesISO(11), fim: hojeISO() })
  const [rel, setRel] = useState(null)
  const [erro, setErro] = useState(null)
  const [gerando, setGerando] = useState(false)

  async function gerar(e) {
    e.preventDefault()
    setErro(null)
    if (periodo.fim < periodo.inicio) { setErro({ message: 'A data final deve ser posterior à data inicial.' }); return }
    setGerando(true)
    try { setRel(await api.get(`/consultor/clientes/${clienteId}/relatorio/`, periodo)) } catch (err) { setErro(err) } finally { setGerando(false) }
  }

  if (clientes.carregando && !clientes.dados) return <Carregando />

  return (
    <>
      <div className="no-print">
        <Cabecalho titulo="Central de Relatórios" subtitulo="Relatórios de evolução patrimonial e análise de investimentos para apresentar ao cliente." />
        <form className="card mb-4" onSubmit={gerar}>
          <div className="card-body row g-3 align-items-end">
            <div className="col-md-4">
              <label className="form-label">Cliente</label>
              <select className="form-select" required value={clienteId || ''} onChange={(e) => { setRel(null); navigate(`/consultor/relatorios/${e.target.value}`) }}>
                <option value="">Selecione...</option>
                {clientes.dados?.map((c) => <option key={c.cliente_id} value={c.cliente_id}>{c.nome}</option>)}
              </select>
            </div>
            <div className="col-md-3"><label className="form-label">Data inicial</label><input type="date" className="form-control" required value={periodo.inicio} onChange={(e) => setPeriodo({ ...periodo, inicio: e.target.value })} /></div>
            <div className="col-md-3"><label className="form-label">Data final</label><input type="date" className="form-control" required value={periodo.fim} onChange={(e) => setPeriodo({ ...periodo, fim: e.target.value })} /></div>
            <div className="col-md-2 d-grid"><button className="btn btn-primary" disabled={!clienteId || gerando}><i className="bi bi-gear me-1" />Gerar relatório</button></div>
          </div>
        </form>
        <Erro erro={erro} />
      </div>
      {gerando && <Carregando texto="Consolidando dados..." />}
      {rel && rel.sem_dados && (
        <div className="alert alert-warning no-print">Não existem transações no período informado. Tente um período diferente (por exemplo, os últimos 12 meses).</div>
      )}
      {rel && !rel.sem_dados && <Relatorio rel={rel} />}
    </>
  )
}

function Relatorio({ rel }) {
  const r = rel.resumo
  return (
    <div className="relatorio">
      <div className="d-flex justify-content-end mb-3 no-print">
        <button className="btn btn-danger" onClick={() => window.print()}><i className="bi bi-file-earmark-pdf me-1" />Exportar em PDF</button>
      </div>
      <div className="card mb-4">
        <div className="card-body">
          <div className="d-flex justify-content-between flex-wrap gap-2">
            <div>
              <div className="text-primary fw-bold">{APP_NOME} · Relatório de Evolução Patrimonial</div>
              <h2 className="h4 mb-0">{rel.cliente.nome}</h2>
              <div className="text-muted small">Período: {data(rel.periodo.inicio)} a {data(rel.periodo.fim)}</div>
            </div>
            <div className="text-end small text-muted">
              Consultor(a): <strong className="text-body">{rel.consultor}</strong><br />Gerado em {dataHora(rel.gerado_em)}
            </div>
          </div>
        </div>
      </div>

      <div className="row g-3 mb-4">
        {[
          ['Receitas no período', brl(r.receitas), 'text-success'],
          ['Despesas no período', brl(r.despesas), 'text-danger'],
          ['Saldo do período', brl(r.saldo), r.saldo >= 0 ? '' : 'text-danger'],
          ['Patrimônio investido', brl(r.patrimonio_fim), ''],
          ['Variação do patrimônio', brl(r.variacao_patrimonio), r.variacao_patrimonio >= 0 ? 'text-success' : 'text-danger'],
          ['Score de saúde financeira', rel.score ? `${rel.score.valor} (${rel.score.faixa})` : '—', ''],
        ].map(([t, v, c]) => (
          <div className="col-6 col-lg-4 col-xl-2" key={t}>
            <div className="card h-100"><div className="card-body py-2"><div className="small text-muted">{t}</div><div className={`fw-semibold ${c}`}>{v}</div></div></div>
          </div>
        ))}
      </div>

      <div className="row g-4 mb-4">
        <div className="col-lg-6">
          <div className="card h-100"><div className="card-header">Evolução patrimonial</div><div className="card-body">
            <GraficoLinha rotulos={rel.evolucao_patrimonial.map((p) => p.rotulo)} series={[
              { rotulo: 'Valor de mercado', valores: rel.evolucao_patrimonial.map((p) => p.investido) },
              { rotulo: 'Valor aplicado', valores: rel.evolucao_patrimonial.map((p) => p.aplicado), cor: '#94a3b8', tracejado: true },
            ]} />
          </div></div>
        </div>
        <div className="col-lg-6">
          <div className="card h-100"><div className="card-header">Receitas × despesas</div><div className="card-body">
            <GraficoReceitasDespesas rotulos={rel.tabela.rotulos} receitas={rel.tabela.totais.receitas} despesas={rel.tabela.totais.despesas} />
          </div></div>
        </div>
      </div>

      <div className="card mb-4">
        <div className="card-header">Análise de investimentos (rentabilidade por ativo)</div>
        <div className="table-responsive">
          <table className="table table-sm mb-0">
            <thead><tr><th>Ativo</th><th>Tipo</th><th>Status</th><th className="text-end">Aplicado</th><th className="text-end">Atual</th><th className="text-end">Rentabilidade</th></tr></thead>
            <tbody>
              {rel.investimentos.itens.map((i) => (
                <tr key={i.id}><td>{i.nome_ativo}</td><td>{i.tipo}</td><td>{i.status}</td><td className="text-end">{brl(i.valor_aplicado)}</td><td className="text-end">{brl(i.valor_atual)}</td>
                  <td className={`text-end ${i.rentabilidade_pct >= 0 ? 'text-success' : 'text-danger'}`}>{pct(i.rentabilidade_pct)}</td></tr>
              ))}
              <tr className="fw-semibold"><td colSpan={3}>Total (ativos)</td><td className="text-end">{brl(rel.investimentos.total_aplicado)}</td><td className="text-end">{brl(rel.investimentos.total_atual)}</td><td className="text-end">{pct(rel.investimentos.rentabilidade_pct)}</td></tr>
            </tbody>
          </table>
        </div>
      </div>

      <div className="card mb-4">
        <div className="card-header">Metas financeiras</div>
        <div className="table-responsive">
          <table className="table table-sm mb-0">
            <thead><tr><th>Meta</th><th>Status</th><th>Data-limite</th><th className="text-end">Acumulado</th><th className="text-end">Alvo</th><th className="text-end">Progresso</th></tr></thead>
            <tbody>
              {rel.metas.map((m) => (
                <tr key={m.id}><td>{m.nome}</td><td>{m.status}</td><td>{data(m.data_limite)}</td><td className="text-end">{brl(m.valor_acumulado)}</td><td className="text-end">{brl(m.valor_alvo)}</td><td className="text-end">{m.progresso.progresso_pct}%</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card mb-4">
        <div className="card-header">Receitas e despesas por categoria e mês</div>
        <TabelaCruzada tabela={rel.tabela} />
      </div>
    </div>
  )
}
