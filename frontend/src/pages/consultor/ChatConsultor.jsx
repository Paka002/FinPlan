import { Link, useParams } from 'react-router-dom'
import Chat from '../../components/Chat'
import { Cabecalho, Carregando, Erro, useApi } from '../../components/ui'
import { brl, data } from '../../format'

// Mesma tela de chat (tela 10), na visão do consultor.
export default function ChatConsultor() {
  const { vinculoId } = useParams()
  const { dados, erro, carregando } = useApi('/vinculos/')
  if (carregando && !dados) return <Carregando />
  const v = dados?.find((x) => String(x.id) === vinculoId)
  if (erro) return <Erro erro={erro} />
  if (!v) return <Erro erro={{ message: 'Conversa não encontrada.' }} />

  return (
    <>
      <Cabecalho titulo={`Chat com ${v.cliente_nome}`} subtitulo={`Cliente desde ${data(v.iniciado_em)} · ${brl(v.valor_mensal)}/mês`}>
        <Link className="btn btn-outline-primary" to={`/consultor/clientes/${v.cliente}`}><i className="bi bi-person-lines-fill me-1" />Análise de perfil</Link>
      </Cabecalho>
      <Chat vinculoId={v.id} ativo={v.status === 'ativo'} />
    </>
  )
}
