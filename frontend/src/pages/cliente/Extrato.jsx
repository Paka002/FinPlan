import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { api } from '../../api'
import { GraficoBarrasEmpilhadas } from '../../components/Graficos'
import TabelaCruzada from '../../components/TabelaCruzada'
import { Cabecalho, Carregando, Erro, ErroCampo, Modal, Vazio, useApi } from '../../components/ui'
import { brl, data, hojeISO } from '../../format'

const FILTRO_VAZIO = { inicio: '', fim: '', categoria: '', tipo: '', busca: '', valor_min: '', valor_max: '' }

function FormTransacao({ inicial, categorias, aoSalvar, aoFechar }) {
  const [f, setF] = useState(inicial || { tipo: 'despesa', categoria: '', descricao: '', valor: '', data_transacao: hojeISO() })
  const [erro, setErro] = useState(null)
  const [salvando, setSalvando] = useState(false)
  const set = (c) => (e) => setF({ ...f, [c]: e.target.value })
  const opcoes = categorias.filter((c) => c.tipo === f.tipo)

  async function salvar(e) {
    e.preventDefault()
    setSalvando(true)
    try {
      const corpo = { categoria: f.categoria, descricao: f.descricao, valor: f.valor, data_transacao: f.data_transacao }
      if (f.id) await api.put(`/transacoes/${f.id}/`, corpo)
      else await api.post('/transacoes/', corpo)
      aoSalvar()
    } catch (err) { setErro(err) } finally { setSalvando(false) }
  }

  return (
    <Modal aberto titulo={f.id ? 'Editar transação' : 'Nova transação'} aoFechar={aoFechar}>
      <form onSubmit={salvar}>
        <Erro erro={erro && !erro.data?.valor && !erro.data?.categoria ? erro : null} />
        <div className="btn-group w-100 mb-3" role="group">
          {['despesa', 'receita'].map((t) => (
            <button type="button" key={t} className={`btn ${f.tipo === t ? (t === 'receita' ? 'btn-success' : 'btn-danger') : 'btn-outline-secondary'}`}
              onClick={() => setF({ ...f, tipo: t, categoria: '' })}>
              {t === 'receita' ? 'Receita' : 'Despesa'}
            </button>
          ))}
        </div>
        <div className="mb-3">
          <label className="form-label">Categoria *</label>
          <select className="form-select" required value={f.categoria} onChange={set('categoria')}>
            <option value="">Selecione...</option>
            {opcoes.map((c) => <option key={c.id} value={c.id}>{c.nome}</option>)}
          </select>
          <ErroCampo erro={erro} campo="categoria" />
        </div>
        <div className="mb-3">
          <label className="form-label">Descrição *</label>
          <input className="form-control" required maxLength={255} value={f.descricao} onChange={set('descricao')} />
        </div>
        <div className="row g-3 mb-3">
          <div className="col-6">
            <label className="form-label">Valor (R$) *</label>
            <input type="number" step="0.01" min="0.01" className="form-control" required value={f.valor} onChange={set('valor')} />
            <ErroCampo erro={erro} campo="valor" />
          </div>
          <div className="col-6">
            <label className="form-label">Data *</label>
            <input type="date" className="form-control" required value={f.data_transacao} onChange={set('data_transacao')} />
          </div>
        </div>
        <div className="d-flex justify-content-end gap-2">
          <button type="button" className="btn btn-outline-secondary" onClick={aoFechar}>Cancelar</button>
          <button className="btn btn-primary" disabled={salvando}>Salvar</button>
        </div>
      </form>
    </Modal>
  )
}

function Lista({ categorias, filtro, setFiltro, abrirNova }) {
  const [aplicado, setAplicado] = useState(filtro)
  const { dados, erro, carregando, recarregar } = useApi('/transacoes/', aplicado)
  const [editando, setEditando] = useState(null)
  const [criando, setCriando] = useState(abrirNova)
  const set = (c) => (e) => setFiltro({ ...filtro, [c]: e.target.value })

  async function excluir(t) {
    if (!window.confirm(`Excluir a transação "${t.descricao}"?`)) return
    await api.del(`/transacoes/${t.id}/`)
    recarregar()
  }

  return (
    <>
      <form className="card mb-3" onSubmit={(e) => { e.preventDefault(); setAplicado(filtro) }}>
        <div className="card-body row g-2 align-items-end">
          <div className="col-6 col-md-2"><label className="form-label small mb-1">De</label><input type="date" className="form-control form-control-sm" value={filtro.inicio} onChange={set('inicio')} /></div>
          <div className="col-6 col-md-2"><label className="form-label small mb-1">Até</label><input type="date" className="form-control form-control-sm" value={filtro.fim} onChange={set('fim')} /></div>
          <div className="col-6 col-md-2">
            <label className="form-label small mb-1">Tipo</label>
            <select className="form-select form-select-sm" value={filtro.tipo} onChange={set('tipo')}>
              <option value="">Todos</option><option value="receita">Receitas</option><option value="despesa">Despesas</option>
            </select>
          </div>
          <div className="col-6 col-md-2">
            <label className="form-label small mb-1">Categoria</label>
            <select className="form-select form-select-sm" value={filtro.categoria} onChange={set('categoria')}>
              <option value="">Todas</option>
              {categorias.map((c) => <option key={c.id} value={c.id}>{c.nome}</option>)}
            </select>
          </div>
          <div className="col-6 col-md-1"><label className="form-label small mb-1">Valor mín.</label><input type="number" className="form-control form-control-sm" value={filtro.valor_min} onChange={set('valor_min')} /></div>
          <div className="col-6 col-md-1"><label className="form-label small mb-1">Valor máx.</label><input type="number" className="form-control form-control-sm" value={filtro.valor_max} onChange={set('valor_max')} /></div>
          <div className="col-12 col-md-2"><label className="form-label small mb-1">Buscar descrição</label><input className="form-control form-control-sm" value={filtro.busca} onChange={set('busca')} /></div>
          <div className="col-12 d-flex gap-2 justify-content-end">
            <button type="button" className="btn btn-sm btn-outline-secondary" onClick={() => { setFiltro(FILTRO_VAZIO); setAplicado(FILTRO_VAZIO) }}>Limpar</button>
            <button className="btn btn-sm btn-primary"><i className="bi bi-funnel me-1" />Filtrar</button>
          </div>
        </div>
      </form>

      <Erro erro={erro} />
      {carregando && !dados ? <Carregando /> : dados && (
        <>
          <div className="row g-3 mb-3">
            <div className="col-6 col-md-3"><div className="card"><div className="card-body py-2"><div className="small text-muted">Transações</div><div className="fw-semibold">{dados.totais.quantidade}</div></div></div></div>
            <div className="col-6 col-md-3"><div className="card"><div className="card-body py-2"><div className="small text-muted">Receitas</div><div className="fw-semibold text-success">{brl(dados.totais.receitas)}</div></div></div></div>
            <div className="col-6 col-md-3"><div className="card"><div className="card-body py-2"><div className="small text-muted">Despesas</div><div className="fw-semibold text-danger">{brl(dados.totais.despesas)}</div></div></div></div>
            <div className="col-6 col-md-3"><div className="card"><div className="card-body py-2"><div className="small text-muted">Saldo</div><div className="fw-semibold">{brl(dados.totais.saldo)}</div></div></div></div>
          </div>
          <div className="card">
            <div className="table-responsive">
              <table className="table table-hover align-middle mb-0">
                <thead><tr><th>Data</th><th>Descrição</th><th>Categoria</th><th className="text-end">Valor</th><th /></tr></thead>
                <tbody>
                  {dados.resultados.map((t) => (
                    <tr key={t.id}>
                      <td className="text-nowrap">{data(t.data_transacao)}</td>
                      <td>{t.descricao}</td>
                      <td><span className={`badge ${t.tipo === 'receita' ? 'text-bg-success' : 'text-bg-light'}`}>{t.categoria_nome}</span></td>
                      <td className={`text-end text-nowrap fw-semibold ${t.tipo === 'receita' ? 'text-success' : 'text-danger'}`}>
                        {t.tipo === 'receita' ? '+' : '−'} {brl(t.valor)}
                      </td>
                      <td className="text-end text-nowrap">
                        <button className="btn btn-sm btn-link" title="Editar" onClick={() => setEditando({ ...t, tipo: t.tipo })}><i className="bi bi-pencil" /></button>
                        <button className="btn btn-sm btn-link text-danger" title="Excluir" onClick={() => excluir(t)}><i className="bi bi-trash" /></button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {!dados.resultados.length && <Vazio icone="bi-search">Nenhuma transação encontrada para os filtros aplicados.</Vazio>}
            </div>
          </div>
        </>
      )}
      <button className="btn btn-primary rounded-circle shadow position-fixed no-print" style={{ right: 24, bottom: 24, width: 56, height: 56 }}
        title="Nova transação" onClick={() => setCriando(true)}><i className="bi bi-plus-lg fs-4" /></button>
      {(criando || editando) && (
        <FormTransacao inicial={editando} categorias={categorias}
          aoFechar={() => { setCriando(false); setEditando(null) }}
          aoSalvar={() => { setCriando(false); setEditando(null); recarregar() }} />
      )}
    </>
  )
}

function Resumo() {
  const [meses, setMeses] = useState(12)
  const { dados, erro, carregando } = useApi('/transacoes/tabela/', { meses })
  return (
    <>
      <div className="d-flex align-items-center gap-2 mb-3">
        <span className="small text-muted">Período:</span>
        {[3, 6, 12].map((m) => (
          <button key={m} className={`btn btn-sm ${meses === m ? 'btn-primary' : 'btn-outline-primary'}`} onClick={() => setMeses(m)}>
            Últimos {m} meses
          </button>
        ))}
      </div>
      <Erro erro={erro} />
      {carregando && !dados ? <Carregando /> : dados && (
        <>
          <div className="card mb-4">
            <div className="card-header">Despesas por categoria e mês</div>
            <div className="card-body">
              <GraficoBarrasEmpilhadas rotulos={dados.rotulos}
                series={dados.linhas.filter((l) => l.tipo === 'despesa' && l.total).map((l) => ({ rotulo: l.categoria, valores: l.valores }))} />
            </div>
          </div>
          <div className="card">
            <div className="card-header">Tabela categoria × mês com totalizações</div>
            <TabelaCruzada tabela={dados} />
          </div>
        </>
      )}
    </>
  )
}

export default function Extrato() {
  const [params] = useSearchParams()
  const [aba, setAba] = useState('lista')
  const [filtro, setFiltro] = useState(FILTRO_VAZIO)
  const [categorias, setCategorias] = useState([])
  useEffect(() => { api.get('/categorias/').then(setCategorias) }, [])

  return (
    <>
      <Cabecalho titulo="Extrato de Transações" subtitulo="Todas as suas receitas e despesas, com filtros e totalizações." />
      <ul className="nav nav-pills mb-3">
        <li className="nav-item"><button className={`nav-link ${aba === 'lista' ? 'active' : ''}`} onClick={() => setAba('lista')}><i className="bi bi-list-ul me-1" />Lançamentos</button></li>
        <li className="nav-item"><button className={`nav-link ${aba === 'resumo' ? 'active' : ''}`} onClick={() => setAba('resumo')}><i className="bi bi-table me-1" />Resumo por categoria × mês</button></li>
      </ul>
      {aba === 'lista'
        ? <Lista categorias={categorias} filtro={filtro} setFiltro={setFiltro} abrirNova={params.get('novo') === '1'} />
        : <Resumo />}
    </>
  )
}
