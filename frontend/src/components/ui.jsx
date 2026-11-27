import { useCallback, useEffect, useState } from 'react'
import { api } from '../api'
import { corScore } from '../format'

// Hook para carregar dados da API com estados de carregamento/erro.
export function useApi(caminho, params) {
  const chave = JSON.stringify(params || {})
  const [dados, setDados] = useState(null)
  const [erro, setErro] = useState(null)
  const [carregando, setCarregando] = useState(true)

  const recarregar = useCallback(async () => {
    if (!caminho) return
    setCarregando(true)
    try {
      setDados(await api.get(caminho, JSON.parse(chave)))
      setErro(null)
    } catch (e) {
      setErro(e)
    } finally {
      setCarregando(false)
    }
  }, [caminho, chave])

  useEffect(() => { recarregar() }, [recarregar])
  return { dados, erro, carregando, recarregar, setDados }
}

export function Carregando({ texto = 'Carregando...' }) {
  return (
    <div className="text-center text-muted py-5">
      <div className="spinner-border text-primary mb-2" role="status" />
      <div>{texto}</div>
    </div>
  )
}

export function Erro({ erro, className = '' }) {
  if (!erro) return null
  return (
    <div className={`alert alert-danger ${className}`} role="alert">
      <i className="bi bi-exclamation-triangle me-2" />
      {erro.message || String(erro)}
    </div>
  )
}

// Mostra o erro de validação de um campo específico vindo do DRF.
export function ErroCampo({ erro, campo }) {
  const msgs = erro?.data?.[campo]
  if (!msgs) return null
  return <div className="invalid-feedback d-block">{[].concat(msgs).join(' ')}</div>
}

export function Kpi({ titulo, valor, icone, cor = 'primary', detalhe }) {
  return (
    <div className="card kpi h-100">
      <div className="card-body d-flex align-items-center gap-3">
        <div className={`kpi-icone bg-${cor}-subtle text-${cor}`}>
          <i className={`bi ${icone}`} />
        </div>
        <div className="min-w-0">
          <div className="text-muted small">{titulo}</div>
          <div className="fs-5 fw-semibold text-truncate">{valor}</div>
          {detalhe && <div className="small text-muted">{detalhe}</div>}
        </div>
      </div>
    </div>
  )
}

export function Barra({ valor, cor, altura = 8 }) {
  const v = Math.max(0, Math.min(100, Number(valor) || 0))
  const c = cor || (v >= 100 ? 'success' : 'primary')
  return (
    <div className="progress" style={{ height: altura }} role="progressbar" aria-valuenow={v} aria-valuemin="0" aria-valuemax="100">
      <div className={`progress-bar bg-${c}`} style={{ width: `${v}%` }} />
    </div>
  )
}

export function ScoreBadge({ score, grande = false }) {
  if (!score && score !== 0) return <span className="badge text-bg-secondary">sem dados</span>
  const v = typeof score === 'object' ? score.valor : score
  return <span className={`badge text-bg-${corScore(v)} ${grande ? 'fs-6' : ''}`}>{v}</span>
}

export function Vazio({ icone = 'bi-inbox', children }) {
  return (
    <div className="text-center text-muted py-4">
      <i className={`bi ${icone} fs-2 d-block mb-2`} />
      {children}
    </div>
  )
}

export function Modal({ titulo, aberto, aoFechar, children, rodape, tamanho = '' }) {
  if (!aberto) return null
  return (
    <>
      <div className="modal d-block" tabIndex="-1" role="dialog" onClick={aoFechar}>
        <div className={`modal-dialog modal-dialog-centered ${tamanho}`} onClick={(e) => e.stopPropagation()}>
          <div className="modal-content">
            <div className="modal-header">
              <h5 className="modal-title">{titulo}</h5>
              <button type="button" className="btn-close" aria-label="Fechar" onClick={aoFechar} />
            </div>
            <div className="modal-body">{children}</div>
            {rodape && <div className="modal-footer">{rodape}</div>}
          </div>
        </div>
      </div>
      <div className="modal-backdrop show" />
    </>
  )
}

export function Cabecalho({ titulo, subtitulo, children }) {
  return (
    <div className="d-flex flex-wrap align-items-end justify-content-between gap-2 mb-4">
      <div>
        <h1 className="h3 mb-1">{titulo}</h1>
        {subtitulo && <p className="text-muted mb-0">{subtitulo}</p>}
      </div>
      {children && <div className="d-flex gap-2 flex-wrap">{children}</div>}
    </div>
  )
}

export function Alertas({ alertas }) {
  if (!alertas?.length) return null
  const icones = { gasto_elevado: 'bi-exclamation-octagon', limite_excedido: 'bi-speedometer', meta_vencida: 'bi-calendar-x' }
  return (
    <div className="mb-4">
      {alertas.map((a, i) => (
        <div key={i} className={`alert ${a.tipo === 'gasto_elevado' ? 'alert-danger' : 'alert-warning'} py-2 mb-2`}>
          <i className={`bi ${icones[a.tipo] || 'bi-info-circle'} me-2`} />
          {a.mensagem}
        </div>
      ))}
    </div>
  )
}
