import { useState } from 'react'
import { api } from '../../api'
import { Barra, Cabecalho, Carregando, Erro, ErroCampo, Modal, Vazio, useApi } from '../../components/ui'
import { brl, data } from '../../format'

function FormMeta({ inicial, aoFechar, aoSalvar }) {
  const [f, setF] = useState(inicial || { nome: '', valor_alvo: '', valor_acumulado: '0', data_limite: '' })
  const [erro, setErro] = useState(null)
  const set = (c) => (e) => setF({ ...f, [c]: e.target.value })

  // simulação de economia necessária (atualiza enquanto o usuário digita)
  let simulacao = null
  if (f.valor_alvo && f.data_limite) {
    const hoje = new Date()
    const lim = new Date(f.data_limite + 'T00:00')
    const meses = Math.max((lim.getFullYear() - hoje.getFullYear()) * 12 + lim.getMonth() - hoje.getMonth(), 1)
    const falta = Math.max(Number(f.valor_alvo) - Number(f.valor_acumulado || 0), 0)
    if (lim > hoje) simulacao = { meses, mensal: falta / meses }
  }

  async function salvar(e) {
    e.preventDefault()
    try {
      const corpo = { nome: f.nome, valor_alvo: f.valor_alvo, valor_acumulado: f.valor_acumulado || 0, data_limite: f.data_limite }
      if (f.id) await api.patch(`/metas/${f.id}/`, corpo)
      else await api.post('/metas/', corpo)
      aoSalvar()
    } catch (err) { setErro(err) }
  }

  return (
    <Modal aberto titulo={f.id ? 'Editar meta' : 'Nova meta financeira'} aoFechar={aoFechar}>
      <form onSubmit={salvar}>
        <Erro erro={erro && !['nome', 'valor_alvo', 'data_limite'].some((k) => erro.data?.[k]) ? erro : null} />
        <div className="mb-3">
          <label className="form-label">Nome da meta *</label>
          <input className="form-control" maxLength={100} required placeholder="Ex.: Comprar carro" value={f.nome} onChange={set('nome')} />
          <ErroCampo erro={erro} campo="nome" />
        </div>
        <div className="row g-3 mb-3">
          <div className="col-6">
            <label className="form-label">Valor-alvo (R$) *</label>
            <input type="number" min="0.01" step="0.01" className="form-control" required value={f.valor_alvo} onChange={set('valor_alvo')} />
            <ErroCampo erro={erro} campo="valor_alvo" />
          </div>
          <div className="col-6">
            <label className="form-label">Já guardado (R$)</label>
            <input type="number" min="0" step="0.01" className="form-control" value={f.valor_acumulado} onChange={set('valor_acumulado')} />
          </div>
          <div className="col-12">
            <label className="form-label">Data-limite *</label>
            <input type="date" className="form-control" required value={f.data_limite} onChange={set('data_limite')} />
            <ErroCampo erro={erro} campo="data_limite" />
          </div>
        </div>
        {simulacao && (
          <div className="alert alert-info small">
            <i className="bi bi-calculator me-1" />Para atingir a meta em {simulacao.meses} mes(es), você precisa guardar
            {' '}<strong>{brl(simulacao.mensal)}</strong> por mês.
          </div>
        )}
        <div className="d-flex justify-content-end gap-2">
          <button type="button" className="btn btn-outline-secondary" onClick={aoFechar}>Cancelar</button>
          <button className="btn btn-primary">{f.id ? 'Salvar' : 'Criar meta'}</button>
        </div>
      </form>
    </Modal>
  )
}

function FormAporte({ meta, aoFechar, aoSalvar }) {
  const [valor, setValor] = useState('')
  const [retirada, setRetirada] = useState(false)
  const [erro, setErro] = useState(null)
  async function salvar(e) {
    e.preventDefault()
    try {
      await api.post(`/metas/${meta.id}/aporte/`, { valor: retirada ? -Math.abs(valor) : Math.abs(valor) })
      aoSalvar()
    } catch (err) { setErro(err) }
  }
  return (
    <Modal aberto titulo={`Movimentar “${meta.nome}”`} aoFechar={aoFechar}>
      <form onSubmit={salvar}>
        <Erro erro={erro} />
        <div className="btn-group w-100 mb-3">
          <button type="button" className={`btn ${!retirada ? 'btn-success' : 'btn-outline-secondary'}`} onClick={() => setRetirada(false)}>Aporte</button>
          <button type="button" className={`btn ${retirada ? 'btn-danger' : 'btn-outline-secondary'}`} onClick={() => setRetirada(true)}>Retirada</button>
        </div>
        <label className="form-label">Valor (R$)</label>
        <input type="number" min="0.01" step="0.01" className="form-control mb-3" required autoFocus value={valor} onChange={(e) => setValor(e.target.value)} />
        <div className="d-flex justify-content-end gap-2">
          <button type="button" className="btn btn-outline-secondary" onClick={aoFechar}>Cancelar</button>
          <button className="btn btn-primary">Confirmar</button>
        </div>
      </form>
    </Modal>
  )
}

export default function Metas() {
  const { dados, erro, carregando, recarregar } = useApi('/metas/')
  const [form, setForm] = useState(null)
  const [aporte, setAporte] = useState(null)

  async function excluir(m) {
    if (!window.confirm(`Excluir a meta "${m.nome}"?`)) return
    await api.del(`/metas/${m.id}/`)
    recarregar()
  }
  async function cancelar(m) {
    await api.patch(`/metas/${m.id}/`, { status: m.status === 'cancelada' ? 'ativa' : 'cancelada' })
    recarregar()
  }
  const fechar = () => { setForm(null); setAporte(null) }
  const salvo = () => { fechar(); recarregar() }

  if (carregando && !dados) return <Carregando />
  const cor = { ativa: 'primary', concluida: 'success', cancelada: 'secondary' }

  return (
    <>
      <Cabecalho titulo="Planejador de Metas" subtitulo="Defina objetivos, acompanhe o progresso e saiba quanto guardar por mês.">
        <button className="btn btn-primary" onClick={() => setForm({})}><i className="bi bi-plus-lg me-1" />Nova meta</button>
      </Cabecalho>
      <Erro erro={erro} />
      {dados && !dados.length && <div className="card"><Vazio icone="bi-bullseye">Você ainda não criou nenhuma meta.</Vazio></div>}
      <div className="row g-4">
        {dados?.map((m) => (
          <div className="col-md-6 col-xl-4" key={m.id}>
            <div className={`card h-100 ${m.status === 'cancelada' ? 'opacity-50' : ''}`}>
              <div className="card-body">
                <div className="d-flex justify-content-between align-items-start mb-2">
                  <h2 className="h6 mb-0">{m.nome}</h2>
                  <span className={`badge text-bg-${cor[m.status]} text-capitalize`}>{m.status === 'concluida' ? 'concluída' : m.status}</span>
                </div>
                <div className="d-flex justify-content-between align-items-baseline">
                  <span className="fs-4 fw-bold text-primary">{m.progresso.progresso_pct}%</span>
                  <span className="small text-muted">{brl(m.valor_acumulado)} / {brl(m.valor_alvo)}</span>
                </div>
                <Barra valor={m.progresso.progresso_pct} altura={12} />
                <ul className="list-unstyled small text-muted mt-3 mb-0">
                  <li><i className="bi bi-calendar-event me-1" />Data-limite: {data(m.data_limite)}</li>
                  {m.status === 'ativa' && (
                    <>
                      <li><i className="bi bi-hourglass-split me-1" />Faltam {brl(m.progresso.valor_faltante)} em {m.progresso.meses_restantes} mes(es)</li>
                      <li><i className="bi bi-piggy-bank me-1" />Economia necessária: <strong className="text-body">{brl(m.progresso.economia_mensal_necessaria)}/mês</strong></li>
                    </>
                  )}
                </ul>
              </div>
              <div className="card-footer bg-transparent d-flex gap-1 flex-wrap">
                {m.status !== 'cancelada' && <button className="btn btn-sm btn-success" onClick={() => setAporte(m)}><i className="bi bi-cash-coin me-1" />Aporte</button>}
                <button className="btn btn-sm btn-outline-secondary" onClick={() => setForm(m)}><i className="bi bi-pencil" /></button>
                <button className="btn btn-sm btn-outline-secondary" onClick={() => cancelar(m)}>{m.status === 'cancelada' ? 'Reativar' : 'Cancelar'}</button>
                <button className="btn btn-sm btn-outline-danger ms-auto" onClick={() => excluir(m)}><i className="bi bi-trash" /></button>
              </div>
            </div>
          </div>
        ))}
      </div>
      {form && <FormMeta inicial={form.id ? form : null} aoFechar={fechar} aoSalvar={salvo} />}
      {aporte && <FormAporte meta={aporte} aoFechar={fechar} aoSalvar={salvo} />}
    </>
  )
}
