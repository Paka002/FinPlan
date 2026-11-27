export const APP_NOME = 'FinPlan'

const moeda = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' })
const numero = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 })

export const brl = (v) => moeda.format(Number(v || 0))
export const num = (v) => numero.format(Number(v || 0))
export const pct = (v) => `${Number(v || 0).toLocaleString('pt-BR', { maximumFractionDigits: 1 })}%`

export function data(iso) {
  if (!iso) return '—'
  const [a, m, d] = iso.slice(0, 10).split('-')
  return `${d}/${m}/${a}`
}

export function dataHora(iso) {
  if (!iso) return '—'
  return new Date(iso).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' })
}

export function hojeISO() {
  const d = new Date()
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset())
  return d.toISOString().slice(0, 10)
}

export function inicioMesISO(mesesAtras = 0) {
  const d = new Date()
  d.setDate(1)
  d.setMonth(d.getMonth() - mesesAtras)
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset())
  return d.toISOString().slice(0, 10)
}

export function corScore(v) {
  if (v == null) return 'secondary'
  if (v >= 750) return 'success'
  if (v >= 500) return 'primary'
  if (v >= 300) return 'warning'
  return 'danger'
}

// Paleta categórica usada em todos os gráficos.
export const CORES = ['#0f766e', '#2563eb', '#d97706', '#9333ea', '#dc2626', '#0891b2', '#65a30d', '#db2777', '#64748b', '#ca8a04']
export const COR_RECEITA = '#16a34a'
export const COR_DESPESA = '#dc2626'
