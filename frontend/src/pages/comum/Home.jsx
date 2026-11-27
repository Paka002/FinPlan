import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { rotaInicial, useAuth } from '../../auth'
import { Marca } from '../../components/Layout'
import { APP_NOME, brl } from '../../format'

const RECURSOS = [
  { icone: 'bi-pie-chart', titulo: 'Dashboard financeiro', texto: 'Receitas, despesas e saldo do mês em gráficos claros, com alertas de gastos elevados.' },
  { icone: 'bi-table', titulo: 'Extrato inteligente', texto: 'Filtre por categoria, período e valor, e veja totais por categoria mês a mês.' },
  { icone: 'bi-bullseye', titulo: 'Metas com progresso', texto: 'Defina objetivos e saiba quanto precisa guardar por mês para chegar lá.' },
  { icone: 'bi-graph-up-arrow', titulo: 'Carteira de investimentos', texto: 'Acompanhe ações, fundos, renda fixa e poupança com evolução patrimonial.' },
  { icone: 'bi-person-badge', titulo: 'Consultores especializados', texto: 'Contrate um consultor, converse pelo chat e receba planejamentos personalizados.' },
  { icone: 'bi-file-earmark-pdf', titulo: 'Relatórios em PDF', texto: 'Consultores geram relatórios de evolução patrimonial prontos para apresentar.' },
]

const DEPOIMENTOS = [
  { nome: 'Juliana, 29', texto: 'Descobri que gastava quase 30% da renda com delivery. Em 4 meses montei minha reserva de emergência.' },
  { nome: 'Ricardo, 41', texto: 'O planejamento que minha consultora enviou mudou a forma como eu organizo o orçamento da família.' },
  { nome: 'Fernanda, 35 (consultora)', texto: 'Acompanho todos os meus clientes em um só painel e vejo na hora quem precisa de atenção.' },
]

// Simulador rápido de poupança (juros compostos com aportes mensais).
function Simulador() {
  const [aporte, setAporte] = useState(500)
  const [meses, setMeses] = useState(24)
  const [taxa, setTaxa] = useState(0.8)
  const r = useMemo(() => {
    const i = taxa / 100
    const total = i === 0 ? aporte * meses : aporte * ((Math.pow(1 + i, meses) - 1) / i)
    return { total, investido: aporte * meses, juros: total - aporte * meses }
  }, [aporte, meses, taxa])

  return (
    <div className="card shadow-lg text-body">
      <div className="card-body p-4">
        <h2 className="h5 mb-3"><i className="bi bi-calculator me-2 text-primary" />Simulador rápido de poupança</h2>
        <div className="row g-3">
          <div className="col-12">
            <label className="form-label small">Quanto você guarda por mês?</label>
            <div className="input-group">
              <span className="input-group-text">R$</span>
              <input type="number" min="0" className="form-control" value={aporte} onChange={(e) => setAporte(Math.max(0, +e.target.value))} />
            </div>
          </div>
          <div className="col-6">
            <label className="form-label small">Por quantos meses?</label>
            <input type="number" min="1" max="600" className="form-control" value={meses} onChange={(e) => setMeses(Math.min(600, Math.max(1, +e.target.value)))} />
          </div>
          <div className="col-6">
            <label className="form-label small">Rendimento (% a.m.)</label>
            <input type="number" step="0.1" min="0" max="5" className="form-control" value={taxa} onChange={(e) => setTaxa(Math.min(5, Math.max(0, +e.target.value)))} />
          </div>
        </div>
        <hr />
        <div className="d-flex justify-content-between small text-muted"><span>Total investido</span><span>{brl(r.investido)}</span></div>
        <div className="d-flex justify-content-between small text-muted"><span>Rendimentos</span><span className="text-success">+ {brl(r.juros)}</span></div>
        <div className="d-flex justify-content-between align-items-baseline mt-2">
          <span className="fw-semibold">Você terá</span>
          <span className="fs-3 fw-bold text-primary">{brl(r.total)}</span>
        </div>
      </div>
    </div>
  )
}

export default function Home() {
  const { usuario } = useAuth()
  return (
    <>
      <section className="hero pb-5">
        <nav className="navbar navbar-dark">
          <div className="container-xl">
            <Marca />
            <div className="d-flex gap-2">
              {usuario ? (
                <Link className="btn btn-light" to={rotaInicial(usuario)}>Ir para minha área</Link>
              ) : (
                <>
                  <Link className="btn btn-outline-light" to="/login">Entrar</Link>
                  <Link className="btn btn-light" to="/cadastro">Criar conta</Link>
                </>
              )}
            </div>
          </div>
        </nav>
        <div className="container-xl py-5">
          <div className="row align-items-center g-5">
            <div className="col-lg-6">
              <h1 className="display-5 fw-bold mb-3">Suas finanças organizadas, com um consultor ao seu lado.</h1>
              <p className="lead mb-4">
                O {APP_NOME} reúne controle de gastos, metas e investimentos em um só lugar e conecta você a
                consultores financeiros que acompanham sua evolução de perto.
              </p>
              <div className="d-flex flex-wrap gap-2">
                <Link to="/cadastro" className="btn btn-light btn-lg"><i className="bi bi-wallet2 me-2" />Quero organizar minhas finanças</Link>
                <Link to="/cadastro?perfil=consultor" className="btn btn-outline-light btn-lg">Sou consultor</Link>
              </div>
            </div>
            <div className="col-lg-5 offset-lg-1"><Simulador /></div>
          </div>
        </div>
      </section>

      <section className="container-xl py-5">
        <h2 className="h3 text-center mb-4">Tudo o que você precisa para cuidar do seu dinheiro</h2>
        <div className="row g-4">
          {RECURSOS.map((r) => (
            <div className="col-md-6 col-lg-4" key={r.titulo}>
              <div className="card h-100 recurso">
                <div className="card-body">
                  <i className={`bi ${r.icone}`} />
                  <h3 className="h6 mt-2">{r.titulo}</h3>
                  <p className="text-muted small mb-0">{r.texto}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="bg-white border-top border-bottom py-5">
        <div className="container-xl">
          <h2 className="h3 text-center mb-4">Quem usa, recomenda</h2>
          <div className="row g-4">
            {DEPOIMENTOS.map((d) => (
              <div className="col-md-4" key={d.nome}>
                <figure className="card h-100 mb-0">
                  <blockquote className="card-body mb-0">
                    <i className="bi bi-quote fs-3 text-primary" />
                    <p className="mb-0">{d.texto}</p>
                  </blockquote>
                  <figcaption className="card-footer bg-transparent small text-muted">— {d.nome}</figcaption>
                </figure>
              </div>
            ))}
          </div>
          <p className="text-center small text-muted mt-3 mb-0">Depoimentos ilustrativos (projeto acadêmico).</p>
        </div>
      </section>

      <section className="container-xl py-5 text-center">
        <h2 className="h3">Comece agora, é gratuito</h2>
        <p className="text-muted">Crie sua conta em menos de um minuto.</p>
        <Link to="/cadastro" className="btn btn-primary btn-lg">Criar minha conta</Link>
      </section>

      <footer className="text-center text-muted small py-4 border-top">
        {APP_NOME} — Plataforma Integrada de Finanças Pessoais e Consultoria de Investimentos · PMR3304 · Escola Politécnica da USP · 2026
      </footer>
    </>
  )
}
