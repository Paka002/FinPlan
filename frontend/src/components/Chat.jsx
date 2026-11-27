import { useEffect, useRef, useState } from 'react'
import { api } from '../api'
import { dataHora } from '../format'
import { Erro, Vazio } from './ui'

const INTERVALO_MS = 4000 // atualização periódica (polling) das mensagens

// Chat entre cliente e consultor de um vínculo (CHT001).
export default function Chat({ vinculoId, ativo = true }) {
  const [mensagens, setMensagens] = useState([])
  const [texto, setTexto] = useState('')
  const [erro, setErro] = useState(null)
  const [enviando, setEnviando] = useState(false)
  const fimRef = useRef(null)
  const ultimoId = useRef(0)

  useEffect(() => {
    let cancelado = false
    ultimoId.current = 0
    setMensagens([])
    async function buscar() {
      try {
        const r = await api.get(`/vinculos/${vinculoId}/mensagens/`, ultimoId.current ? { apos: ultimoId.current } : undefined)
        if (cancelado || !r.mensagens.length) return
        ultimoId.current = r.mensagens[r.mensagens.length - 1].id
        setMensagens((m) => [...m, ...r.mensagens.filter((n) => !m.some((x) => x.id === n.id))])
      } catch (e) { if (!cancelado) setErro(e) }
    }
    buscar()
    const t = setInterval(buscar, INTERVALO_MS)
    return () => { cancelado = true; clearInterval(t) }
  }, [vinculoId])

  useEffect(() => { fimRef.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' }) }, [mensagens.length])

  async function enviar(e) {
    e.preventDefault()
    if (!texto.trim()) return
    setEnviando(true)
    try {
      const m = await api.post(`/vinculos/${vinculoId}/mensagens/`, { conteudo: texto })
      ultimoId.current = Math.max(ultimoId.current, m.id)
      setMensagens((ms) => [...ms, m])
      setTexto('')
      setErro(null)
    } catch (err) { setErro(err) } finally { setEnviando(false) }
  }

  return (
    <div className="card">
      <div className="card-body chat-corpo">
        {!mensagens.length && <Vazio icone="bi-chat-square-text">Nenhuma mensagem ainda. Diga olá!</Vazio>}
        {mensagens.map((m) => (
          <div key={m.id} className={`balao ${m.minha ? 'minha' : 'outra'}`}>
            {!m.minha && <div className="small fw-semibold">{m.remetente_nome}</div>}
            <div style={{ whiteSpace: 'pre-wrap' }}>{m.conteudo}</div>
            <div className="hora text-end">
              {dataHora(m.enviada_em)}
              {m.minha && <i className={`bi ${m.lida_em ? 'bi-check2-all' : 'bi-check2'} ms-1`} title={m.lida_em ? 'Lida' : 'Enviada'} />}
            </div>
          </div>
        ))}
        <div ref={fimRef} />
      </div>
      <div className="card-footer bg-white">
        <Erro erro={erro} className="py-1 small" />
        {ativo ? (
          <form className="d-flex gap-2" onSubmit={enviar}>
            <input className="form-control" placeholder="Digite sua mensagem..." maxLength={1000} value={texto} onChange={(e) => setTexto(e.target.value)} />
            <button className="btn btn-primary" disabled={enviando || !texto.trim()} title="Enviar"><i className="bi bi-send" /></button>
          </form>
        ) : <div className="text-muted small">Este vínculo não está ativo; não é possível enviar mensagens.</div>}
      </div>
    </div>
  )
}
