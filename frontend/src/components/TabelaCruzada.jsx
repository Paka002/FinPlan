import { brl } from '../format'

// Exibição da entidade multidimensional TRANSACAO: tabela cruzada
// CATEGORIA × MÊS com totais por linha (categoria), por coluna (mês)
// e total geral, separando receitas e despesas.
export default function TabelaCruzada({ tabela }) {
  if (!tabela) return null
  const { rotulos, linhas, totais, total_geral: geral } = tabela
  const grupos = [
    { tipo: 'receita', titulo: 'Receitas', classe: 'text-success', totais: totais.receitas, total: geral.receitas },
    { tipo: 'despesa', titulo: 'Despesas', classe: 'text-danger', totais: totais.despesas, total: geral.despesas },
  ]
  const valor = (v) => (v ? brl(v) : <span className="text-muted">—</span>)

  return (
    <div className="table-responsive tabela-cruzada">
      <table className="table table-sm table-hover align-middle mb-0">
        <thead>
          <tr>
            <th className="sticky-col">Categoria</th>
            {rotulos.map((r) => <th key={r} className="text-end">{r}</th>)}
            <th className="text-end">Total</th>
            <th className="text-end">Média/mês</th>
          </tr>
        </thead>
        <tbody>
          {grupos.map((g) => (
            <Grupo key={g.tipo} g={g} linhas={linhas.filter((l) => l.tipo === g.tipo)} valor={valor} meses={rotulos.length} />
          ))}
          <tr className="table-dark fw-semibold">
            <td className="sticky-col">Saldo (receitas − despesas)</td>
            {totais.saldo.map((v, i) => (
              <td key={i} className={`text-end ${v < 0 ? 'text-danger-emphasis' : ''}`}>{brl(v)}</td>
            ))}
            <td className="text-end">{brl(geral.saldo)}</td>
            <td className="text-end">{brl(geral.saldo / rotulos.length)}</td>
          </tr>
        </tbody>
      </table>
    </div>
  )
}

function Grupo({ g, linhas, valor, meses }) {
  return (
    <>
      <tr className="table-light">
        <td colSpan={meses + 3} className={`fw-semibold sticky-col ${g.classe}`}>{g.titulo}</td>
      </tr>
      {linhas.map((l) => (
        <tr key={l.categoria_id}>
          <td className="sticky-col ps-3">{l.categoria}</td>
          {l.valores.map((v, i) => <td key={i} className="text-end">{valor(v)}</td>)}
          <td className="text-end fw-semibold">{valor(l.total)}</td>
          <td className="text-end text-muted">{valor(l.media)}</td>
        </tr>
      ))}
      <tr className="fw-semibold border-top">
        <td className={`sticky-col ${g.classe}`}>Total de {g.titulo.toLowerCase()}</td>
        {g.totais.map((v, i) => <td key={i} className={`text-end ${g.classe}`}>{brl(v)}</td>)}
        <td className={`text-end ${g.classe}`}>{brl(g.total)}</td>
        <td className={`text-end ${g.classe}`}>{brl(g.total / meses)}</td>
      </tr>
    </>
  )
}
