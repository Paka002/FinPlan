import { useEffect, useState } from 'react'
import { api } from '../../api'
import { GraficoLinha, GraficoPizza } from '../../components/Graficos'
import { Cabecalho, Carregando, Erro, ErroCampo, Kpi, Modal, Vazio, useApi } from '../../components/ui'
import { brl, data, hojeISO, pct } from '../../format'

function FormInvestimento({ tipos, aoFechar, aoSalvar }) {
  const [f, setF] = useState({ tipo: '', nome_ativo: '', valor_aplicado: '', data_aplicacao: hojeISO() })
  const [erro, setErro] = useState(null)
  const set = (c) => (e) => setF({ ...f, [c]: e.target.value })
  async function salvar(e) {
    e.preventDefault()
    try { await api.post('/investimentos/', f); aoSalvar() } catch (err) { setErro(err) }
  }
  return (
    <Modal aberto titulo="Novo investimento" aoFechar={aoFechar}>
      <form onSubmit={salvar}>
        <Erro erro={erro && !['valor_aplicado', 'data_aplicacao'].some((k) => erro.data?.[k]) ? erro : null} />
        <div className="mb-3">
          <label className="form-label">Tipo de investimento *</label>
          <select className="form-select" required value={f.tipo} onChange={set('tipo')}>
            <option value="">Selecione...</option>
            {tipos.map((t) => <option key={t.id} value={t.id}>{t.nome}</option>)}
          </select>
        </div>
        <div className="mb-3">
          <label className="form-label">Nome do ativo *</label>
          <input className="form-control" maxLength={100} required placeholder="Ex.: Tesouro Selic 2029, PETR4" value={f.nome_ativo} onChange={set('nome_ativo')} />
        </div>
        <div className="row g-3 mb-3">
          <div className="col-6">
            <label className="form-label">Valor aplicado (R$) *</label>
            <input type="number" min="0.01" step="0.01" className="form-control" required value={f.valor_aplicado} onChange={set('valor_aplicado')} />
            <ErroCampo erro={erro} campo="valor_aplicado" />
          </div>
          <div className="col-6">
            <label className="form-label">Data da aplicação *</label>
            <input type="date" className="form-control" required max={hojeISO()} value={f.data_aplicacao} onChange={set('data_aplicacao')} />
            <ErroCampo erro={erro} campo="data_aplicacao" />
          </div>
        </div>
        <div className="d-flex justify-content-end gap-2">
          <button type="button" className="btn btn-outline-secondary" onClick={aoFechar}>Cancelar</button>
          <button className="btn btn-primary">Cadastrar</button>
        </div>
      </form>
    </Modal>
  )
}

function FormValor({ inv, aoFechar, aoSalvar }) {
  const [f, setF] = useState({ data_referencia: hojeISO(), valor_mercado: inv.valor_atual })
  const [erro, setErro] = useState(null)
  async function salvar(e) {
    e.preventDefault()
    try { await api.post(`/investimentos/${inv.id}/historico/`, f); aoSalvar() } catch (err) { setErro(err) }
  }
  return (
    <Modal aberto titulo={`Atualizar valor de ${inv.nome_ativo}`} aoFechar={aoFechar}>
      <form onSubmit={salvar}>
        <Erro erro={erro} />
        <p className="small text-muted">Informe o valor de mercado do ativo na data de referência (consulte seu banco ou corretora).</p>
        <div className="row g-3 mb-3">
          <div className="col-6">
            <label className="form-label">Data de referência</label>
            <input type="date" className="form-control" required min={inv.data_aplicacao} max={hojeISO()} value={f.data_referencia} onChange={(e) => setF({ ...f, data_referencia: e.target.value })} />
          </div>
          <div className="col-6">
            <label className="form-label">Valor de mercado (R$)</label>
            <input type="number" min="0" step="0.01" className="form-control" required value={f.valor_mercado} onChange={(e) => setF({ ...f, valor_mercado: e.target.value })} />
          </div>
        </div>
        {inv.historico.length > 0 && (
          <details className="mb-3 small">
            <summary>Histórico registrado ({inv.historico.length})</summary>
            <ul className="mb-0 mt-2">
              {[...inv.historico].reverse().map((h) => <li key={h.id}>{data(h.data_referencia)}: {brl(h.valor_mercado)}</li>)}
            </ul>
          </details>
        )}
        <div className="d-flex justify-content-end gap-2">
          <button type="button" className="btn btn-outline-secondary" onClick={aoFechar}>Cancelar</button>
          <button className="btn btn-primary">Salvar</button>
        </div>
      </form>
    </Modal>
  )
}

export default function Investimentos() {
  const lista = useApi('/investimentos/')
  const resumo = useApi('/investimentos/resumo/')
  const [tipos, setTipos] = useState([])
  const [novo, setNovo] = useState(false)
  const [atualizando, setAtualizando] = useState(null)
  useEffect(() => { api.get('/tipos-investimento/').then(setTipos) }, [])

  const recarregar = () => { lista.recarregar(); resumo.recarregar() }
  async function resgatar(inv) {
    if (!window.confirm(`Marcar ${inv.nome_ativo} como resgatado?`)) return
    await api.patch(`/investimentos/${inv.id}/`, { status: inv.status === 'ativo' ? 'resgatado' : 'ativo' })
    recarregar()
  }
  async function excluir(inv) {
    if (!window.confirm(`Excluir ${inv.nome_ativo} e todo o seu histórico?`)) return
    await api.del(`/investimentos/${inv.id}/`)
    recarregar()
  }

  if ((lista.carregando && !lista.dados) || (resumo.carregando && !resumo.dados)) return <Carregando />
  const r = resumo.dados
  const fechar = () => { setNovo(false); setAtualizando(null) }
  const salvo = () => { fechar(); recarregar() }

  return (
    <>
      <Cabecalho titulo="Carteira de Investimentos" subtitulo="Ações, fundos, renda fixa e poupança em um só lugar.">
        <button className="btn btn-primary" onClick={() => setNovo(true)}><i className="bi bi-plus-lg me-1" />Novo investimento</button>
      </Cabecalho>
      <Erro erro={lista.erro || resumo.erro} />
      {r && (
        <>
          <div className="row g-3 mb-4">
            <div className="col-md-4"><Kpi titulo="Total aplicado" valor={brl(r.total_aplicado)} icone="bi-box-arrow-in-down" /></div>
            <div className="col-md-4"><Kpi titulo="Valor atual" valor={brl(r.total_atual)} icone="bi-graph-up-arrow" cor="info" /></div>
            <div className="col-md-4"><Kpi titulo="Rentabilidade" valor={pct(r.rentabilidade_pct)} icone="bi-percent" cor={r.rentabilidade_pct >= 0 ? 'success' : 'danger'} detalhe={brl(r.total_atual - r.total_aplicado)} /></div>
          </div>
          <div className="row g-4 mb-4">
            <div className="col-lg-8">
              <div className="card h-100">
                <div className="card-header">Evolução patrimonial (12 meses)</div>
                <div className="card-body">
                  <GraficoLinha rotulos={r.evolucao.map((p) => p.rotulo)} series={[
                    { rotulo: 'Valor de mercado', valores: r.evolucao.map((p) => p.investido) },
                    { rotulo: 'Valor aplicado', valores: r.evolucao.map((p) => p.aplicado), cor: '#94a3b8', tracejado: true },
                  ]} />
                </div>
              </div>
            </div>
            <div className="col-lg-4">
              <div className="card h-100">
                <div className="card-header">Distribuição por tipo</div>
                <div className="card-body">
                  {r.por_tipo.length
                    ? <GraficoPizza rotulos={r.por_tipo.map((t) => t.tipo)} valores={r.por_tipo.map((t) => t.total)} />
                    : <Vazio>Sem investimentos ativos.</Vazio>}
                </div>
              </div>
            </div>
          </div>
        </>
      )}
      <div className="card">
        <div className="card-header">Meus ativos</div>
        <div className="table-responsive">
          <table className="table table-hover align-middle mb-0">
            <thead><tr><th>Ativo</th><th>Tipo</th><th>Aplicação</th><th className="text-end">Aplicado</th><th className="text-end">Atual</th><th className="text-end">Rentab.</th><th /></tr></thead>
            <tbody>
              {lista.dados?.map((i) => (
                <tr key={i.id} className={i.status === 'resgatado' ? 'text-muted' : ''}>
                  <td className="fw-semibold">{i.nome_ativo} {i.status === 'resgatado' && <span className="badge text-bg-secondary ms-1">resgatado</span>}</td>
                  <td>{i.tipo_nome}</td>
                  <td>{data(i.data_aplicacao)}</td>
                  <td className="text-end">{brl(i.valor_aplicado)}</td>
                  <td className="text-end">{brl(i.valor_atual)}</td>
                  <td className={`text-end fw-semibold ${i.rentabilidade_pct >= 0 ? 'text-success' : 'text-danger'}`}>{pct(i.rentabilidade_pct)}</td>
                  <td className="text-end text-nowrap">
                    <button className="btn btn-sm btn-outline-primary me-1" onClick={() => setAtualizando(i)} title="Atualizar valor de mercado"><i className="bi bi-arrow-repeat" /></button>
                    <button className="btn btn-sm btn-outline-secondary me-1" onClick={() => resgatar(i)} title={i.status === 'ativo' ? 'Resgatar' : 'Reativar'}><i className="bi bi-box-arrow-up" /></button>
                    <button className="btn btn-sm btn-outline-danger" onClick={() => excluir(i)} title="Excluir"><i className="bi bi-trash" /></button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {lista.dados && !lista.dados.length && <Vazio icone="bi-graph-up">Nenhum investimento cadastrado.</Vazio>}
        </div>
      </div>
      {novo && <FormInvestimento tipos={tipos} aoFechar={fechar} aoSalvar={salvo} />}
      {atualizando && <FormValor inv={atualizando} aoFechar={fechar} aoSalvar={salvo} />}
    </>
  )
}
