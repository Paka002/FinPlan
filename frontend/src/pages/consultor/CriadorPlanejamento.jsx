import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../../api'
import { Cabecalho, Carregando, Erro, useApi } from '../../components/ui'
import { brl, data } from '../../format'

// Tela 14 - Criador de Planejamento (PLN001).
export default function CriadorPlanejamento() {
  const { clienteId } = useParams()
  const navigate = useNavigate()
  const analise = useApi(`/consultor/clientes/${clienteId}/analise/`)
  const [historico, setHistorico] = useState([])
  const [limites, setLimites] = useState({})
  const [obs, setObs] = useState('')
  const [erro, setErro] = useState(null)
  const [enviando, setEnviando] = useState(false)

  const d = analise.dados
  const despesas = d ? d.tabela.linhas.filter((l) => l.tipo === 'despesa') : []

  useEffect(() => {
    if (!d) return
    api.get(`/vinculos/${d.vinculo_id}/planejamentos/`).then((h) => {
      setHistorico(h)
      const atual = h.find((p) => p.status !== 'substituido') || h[0]
      const inicial = {}
      d.tabela.linhas.filter((l) => l.tipo === 'despesa').forEach((l) => {
        const lim = atual?.limites.find((x) => x.categoria === l.categoria_id)
        inicial[l.categoria_id] = lim ? String(lim.valor_limite_mensal) : ''
      })
      setLimites(inicial)
    })
  }, [d])

  if (analise.carregando && !d) return <Carregando />
  if (analise.erro) return <Erro erro={analise.erro} />

  // média dos últimos 3 meses por categoria, usada como sugestão
  const media3 = (l) => l.valores.slice(-3).reduce((a, b) => a + b, 0) / 3
  const total = Object.values(limites).reduce((a, v) => a + (Number(v) || 0), 0)
  const rendaMedia = d.tabela.totais.receitas.slice(-3).reduce((a, b) => a + b, 0) / 3

  function sugerir() {
    const s = {}
    despesas.forEach((l) => { s[l.categoria_id] = String(Math.round(media3(l) * 0.9 / 10) * 10) })
    setLimites(s)
  }

  async function enviar(e) {
    e.preventDefault()
    setErro(null)
    const lista = Object.entries(limites).filter(([, v]) => v !== '').map(([categoria, v]) => ({ categoria: Number(categoria), valor_limite_mensal: v }))
    if (lista.some((l) => Number(l.valor_limite_mensal) < 0)) { setErro({ message: 'Os limites devem ser maiores ou iguais a zero.' }); return }
    setEnviando(true)
    try {
      await api.post(`/vinculos/${d.vinculo_id}/planejamentos/`, { observacoes: obs, limites: lista })
      navigate(`/consultor/clientes/${clienteId}`)
    } catch (err) { setErro(err) } finally { setEnviando(false) }
  }

  const versaoAtual = historico.find((p) => p.status !== 'substituido')
  return (
    <>
      <Cabecalho titulo="Criador de Planejamento" subtitulo={`Plano de gastos personalizado para ${d.cliente.nome}`}>
        <Link className="btn btn-outline-secondary" to={`/consultor/clientes/${clienteId}`}><i className="bi bi-arrow-left me-1" />Voltar à análise</Link>
      </Cabecalho>
      <div className="row g-4">
        <div className="col-lg-8">
          <form className="card" onSubmit={enviar}>
            <div className="card-header d-flex justify-content-between align-items-center">
              <span>Limites orçamentários mensais por categoria</span>
              <button type="button" className="btn btn-sm btn-outline-primary" onClick={sugerir}><i className="bi bi-magic me-1" />Sugerir (média − 10%)</button>
            </div>
            <div className="card-body">
              <Erro erro={erro} />
              <div className="table-responsive">
                <table className="table align-middle">
                  <thead><tr><th>Categoria</th><th className="text-end">Média 3 meses</th><th className="text-end">Gasto mês atual</th><th style={{ width: 180 }}>Limite (R$)</th></tr></thead>
                  <tbody>
                    {despesas.map((l) => (
                      <tr key={l.categoria_id}>
                        <td>{l.categoria}</td>
                        <td className="text-end text-muted">{brl(media3(l))}</td>
                        <td className="text-end text-muted">{brl(l.valores[l.valores.length - 1])}</td>
                        <td>
                          <input type="number" min="0" step="0.01" className="form-control form-control-sm" placeholder="sem limite"
                            value={limites[l.categoria_id] ?? ''} onChange={(e) => setLimites({ ...limites, [l.categoria_id]: e.target.value })} />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr className="fw-semibold"><td>Total dos limites</td><td /><td className="text-end small text-muted">renda média: {brl(rendaMedia)}</td><td>{brl(total)}</td></tr>
                  </tfoot>
                </table>
              </div>
              {rendaMedia > 0 && (
                <div className={`alert ${total > rendaMedia ? 'alert-danger' : 'alert-success'} small py-2`}>
                  Os limites somam {((total / rendaMedia) * 100).toFixed(0)}% da renda média do cliente
                  {total <= rendaMedia && <> — sobra potencial de {brl(rendaMedia - total)}/mês para poupança.</>}
                </div>
              )}
              <label className="form-label">Observações e recomendações</label>
              <textarea className="form-control" rows={4} maxLength={500} value={obs} onChange={(e) => setObs(e.target.value)}
                placeholder="Ex.: Reduza pedidos de delivery e direcione a diferença para a meta da viagem." />
              <div className="form-text text-end">{obs.length}/500</div>
            </div>
            <div className="card-footer bg-transparent text-end">
              <button className="btn btn-primary" disabled={enviando || !Object.values(limites).some((v) => v !== '')}>
                <i className="bi bi-send me-1" />{versaoAtual ? `Atualizar (enviar versão ${versaoAtual.numero_versao + 1})` : 'Enviar recomendação'}
              </button>
            </div>
          </form>
        </div>
        <div className="col-lg-4">
          <div className="card">
            <div className="card-header">Versões enviadas</div>
            <ul className="list-group list-group-flush">
              {historico.map((p) => (
                <li className="list-group-item" key={p.id}>
                  <div className="d-flex justify-content-between">
                    <strong>Versão {p.numero_versao}</strong>
                    <span className={`badge ${p.status === 'substituido' ? 'text-bg-light' : p.status === 'visualizado' ? 'text-bg-success' : 'text-bg-warning'}`}>{p.status}</span>
                  </div>
                  <div className="small text-muted">{data(p.criado_em)} · {p.limites.length} categorias · {brl(p.total_limites)}</div>
                  {p.observacoes && <div className="small fst-italic mt-1">“{p.observacoes}”</div>}
                </li>
              ))}
              {!historico.length && <li className="list-group-item small text-muted">Nenhum planejamento enviado ainda.</li>}
            </ul>
          </div>
        </div>
      </div>
    </>
  )
}
