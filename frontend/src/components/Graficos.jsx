import {
  ArcElement, BarElement, CategoryScale, Chart as ChartJS, Filler, Legend, LinearScale,
  LineElement, PointElement, Tooltip,
} from 'chart.js'
import { Bar, Doughnut, Line } from 'react-chartjs-2'
import { brl, CORES, COR_DESPESA, COR_RECEITA } from '../format'

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend, Filler)
ChartJS.defaults.font.family = "'Inter', system-ui, sans-serif"
ChartJS.defaults.color = '#64748b'

const tooltipMoeda = {
  callbacks: { label: (ctx) => `${ctx.dataset.label || ctx.label}: ${brl(ctx.raw)}` },
}
const eixoMoeda = {
  ticks: { callback: (v) => brl(v).replace(',00', '') },
  grid: { color: '#e2e8f0' },
}

export function GraficoPizza({ rotulos, valores, altura = 260 }) {
  return (
    <div style={{ height: altura }}>
      <Doughnut
        data={{ labels: rotulos, datasets: [{ data: valores, backgroundColor: CORES, borderWidth: 2, borderColor: '#fff' }] }}
        options={{
          maintainAspectRatio: false,
          cutout: '62%',
          plugins: {
            legend: { position: 'right', labels: { boxWidth: 12 } },
            tooltip: { callbacks: { label: (c) => `${c.label}: ${brl(c.raw)}` } },
          },
        }}
      />
    </div>
  )
}

export function GraficoReceitasDespesas({ rotulos, receitas, despesas, altura = 260 }) {
  return (
    <div style={{ height: altura }}>
      <Bar
        data={{
          labels: rotulos,
          datasets: [
            { label: 'Receitas', data: receitas, backgroundColor: COR_RECEITA, borderRadius: 4 },
            { label: 'Despesas', data: despesas, backgroundColor: COR_DESPESA, borderRadius: 4 },
          ],
        }}
        options={{
          maintainAspectRatio: false,
          plugins: { tooltip: tooltipMoeda, legend: { position: 'bottom' } },
          scales: { y: eixoMoeda, x: { grid: { display: false } } },
        }}
      />
    </div>
  )
}

export function GraficoLinha({ rotulos, series, altura = 260 }) {
  return (
    <div style={{ height: altura }}>
      <Line
        data={{
          labels: rotulos,
          datasets: series.map((s, i) => ({
            label: s.rotulo,
            data: s.valores,
            borderColor: s.cor || CORES[i],
            backgroundColor: (s.cor || CORES[i]) + '22',
            fill: i === 0,
            tension: 0.3,
            pointRadius: 3,
            borderDash: s.tracejado ? [6, 4] : undefined,
          })),
        }}
        options={{
          maintainAspectRatio: false,
          interaction: { mode: 'index', intersect: false },
          plugins: { tooltip: tooltipMoeda, legend: { position: 'bottom' } },
          scales: { y: eixoMoeda, x: { grid: { display: false } } },
        }}
      />
    </div>
  )
}

export function GraficoBarrasEmpilhadas({ rotulos, series, altura = 300 }) {
  return (
    <div style={{ height: altura }}>
      <Bar
        data={{
          labels: rotulos,
          datasets: series.map((s, i) => ({ label: s.rotulo, data: s.valores, backgroundColor: CORES[i % CORES.length] })),
        }}
        options={{
          maintainAspectRatio: false,
          plugins: { tooltip: tooltipMoeda, legend: { position: 'bottom', labels: { boxWidth: 12 } } },
          scales: { x: { stacked: true, grid: { display: false } }, y: { ...eixoMoeda, stacked: true } },
        }}
      />
    </div>
  )
}

export function GraficoBarras({ rotulos, valores, rotulo, cor = CORES[0], altura = 240, moeda = true, max }) {
  return (
    <div style={{ height: altura }}>
      <Bar
        data={{ labels: rotulos, datasets: [{ label: rotulo, data: valores, backgroundColor: cor, borderRadius: 4 }] }}
        options={{
          maintainAspectRatio: false,
          plugins: { legend: { display: false }, tooltip: moeda ? tooltipMoeda : undefined },
          scales: { y: moeda ? eixoMoeda : { max, beginAtZero: true }, x: { grid: { display: false } } },
        }}
      />
    </div>
  )
}
