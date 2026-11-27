"""Conteúdo textual da Especificação de Casos de Uso (versão 2.0)."""

CONCEITOS = [
    ("Perfil de Usuário", "definido no cadastro e imutável: **Cliente** (pessoa que gerencia as próprias finanças) "
     "ou **Consultor Financeiro** (especialista que presta consultoria). Um usuário possui exatamente um perfil."),
    ("Visitante", "pessoa que acessa a plataforma sem estar autenticada."),
    ("Categoria de Transação", "classificação de uma transação. Cada categoria pertence a um tipo: "
     "**Receita** (Salário, Renda Extra, Outras Receitas) ou **Despesa** (Alimentação, Moradia, Transporte, "
     "Saúde, Educação, Lazer, Outras Despesas). O tipo da transação é o tipo da sua categoria."),
    ("Tipo de Investimento", "classificação de um ativo: Ação, Fundo de Investimento, Renda Fixa ou Poupança."),
    ("Valor de Mercado", "valor de um investimento em uma data de referência, informado pelo Cliente. O valor "
     "atual de um ativo é o último valor de mercado registrado (ou o valor aplicado, se não houver registro)."),
    ("Vínculo de Consultoria", "relação entre um Cliente e um Consultor Financeiro. Estados: **Pendente** "
     "(solicitado pelo Cliente), **Ativo** (aceito pelo Consultor), **Recusado** e **Encerrado**. Um Cliente "
     "pode ter no máximo um vínculo pendente ou ativo por vez. Somente com vínculo ativo o Consultor acessa os "
     "dados financeiros do Cliente e as partes trocam mensagens."),
    ("Planejamento", "recomendação enviada pelo Consultor, composta por limites orçamentários mensais por "
     "categoria de despesa e observações. Cada envio gera uma nova **versão**; a versão anterior passa ao "
     "estado **Substituído**. Estados da versão vigente: **Enviado** e **Visualizado**."),
    ("Status de Engajamento", "**Ativo** quando o Cliente registrou transação ou enviou mensagem nos últimos "
     "30 dias; caso contrário, **Inativo**."),
    ("Alerta de Gasto Elevado", "gerado quando as despesas do mês corrente ultrapassam 90% das receitas do "
     "mês. Também são gerados alertas de **limite excedido** (gasto do mês em uma categoria acima do limite "
     "do planejamento vigente) e de **meta vencida**."),
    ("Score de Saúde Financeira", "indicador de 0 a 1000 calculado sobre os últimos 3 meses: até 500 pontos "
     "pela taxa de poupança ((receitas − despesas) / receitas, com 30% ou mais valendo a pontuação máxima); até "
     "300 pontos pela reserva investida medida em meses de despesa (6 meses = máximo); até 200 pontos pela "
     "proporção de meses sem déficit. Faixas: Excelente (≥ 750), Boa (≥ 500), Atenção (≥ 300) e Crítica."),
    ("Tabela Categoria × Mês", "visão da entidade multidimensional TRANSAÇÃO: valores agrupados por categoria "
     "(linhas) e mês (colunas), com totais por categoria, por mês, total geral, média mensal e saldo."),
]

# Cada caso de uso: código, nome, tela(s), descrição, atores, pré-condições,
# fluxo básico (strings; listas aninhadas = subitens), figuras, fluxos
# alternativos (título, passos), requerimentos especiais, pós-condições.
CASOS = [
    dict(
        codigo="HOM001", nome="Simular Poupança na Página Inicial", telas="1 - Home",
        descricao="Apresenta ao Visitante os benefícios da plataforma e permite simular, sem cadastro, quanto "
                  "um valor guardado mensalmente renderá ao longo do tempo.",
        atores="Visitante.",
        pre=["Nenhuma pré-condição especial é requerida."],
        basico=[
            "O ator acessa o endereço da plataforma.",
            "O sistema exibe a Home com: apresentação da plataforma, simulador rápido de poupança, recursos "
            "oferecidos, depoimentos ilustrativos e botões \"Entrar\" e \"Criar conta\".",
            "O ator informa no simulador os seguintes dados:",
            ["aporte mensal, numérico maior ou igual a zero, obrigatório (padrão R$ 500,00);",
             "prazo em meses, inteiro de 1 a 600, obrigatório (padrão 24);",
             "rendimento mensal em %, numérico de 0 a 5, obrigatório (padrão 0,8% a.m.)."],
            "O sistema calcula e exibe, a cada alteração, o total investido, os rendimentos e o valor final.",
            "O ator seleciona \"Criar conta\" ou \"Quero organizar minhas finanças\" e o sistema inicia o caso "
            "de uso Realizar Cadastro de Usuário (CAD001).",
        ],
        figuras=[("01_home.png", "Tela 1 - Home com simulador rápido de poupança")],
        alternativos=[
            ("Acesso ao login", ["O ator seleciona \"Entrar\" e o sistema inicia o caso de uso Realizar Login (LOG001)."]),
            ("Ator já autenticado", ["O sistema substitui os botões por \"Ir para minha área\", que leva ao dashboard do perfil do ator."]),
        ],
        especiais=["O valor final é calculado no navegador, sem requisição ao servidor, pela fórmula de "
                   "juros compostos com aportes mensais: VF = A × ((1 + i)^n − 1) / i (com i = 0, VF = A × n)."],
        pos=["Simulação exibida ao Visitante; nenhum dado é armazenado."],
    ),
    dict(
        codigo="CAD001", nome="Realizar Cadastro de Usuário", telas="3 - Cadastro",
        descricao="Destina-se ao cadastro de novos usuários, que escolhem o perfil Cliente (\"Gerenciar "
                  "Finanças\") ou Consultor Financeiro (\"Prestar Consultoria\").",
        atores="Visitante.",
        pre=["Nenhuma pré-condição especial é requerida."],
        basico=[
            "O ator acessa a tela de Cadastro a partir da Home ou da tela de Login.",
            "O sistema solicita a seleção do perfil: \"Gerenciar Finanças\" (Cliente) ou \"Prestar Consultoria\" "
            "(Consultor Financeiro).",
            "O ator seleciona o perfil desejado.",
            "O sistema exibe o formulário de cadastro, solicitando os seguintes dados:",
            ["nome completo, string com até 150 caracteres, obrigatório;",
             "e-mail, string em formato válido de e-mail com até 255 caracteres, obrigatório, único na base;",
             "CPF, 11 dígitos numéricos (aceita máscara 000.000.000-00), obrigatório, único na base e válido "
             "segundo os dígitos verificadores;",
             "senha, string com no mínimo 8 caracteres contendo ao menos uma letra e um número, obrigatório;",
             "confirmação de senha, idêntica ao campo senha, obrigatório;",
             "telefone, com DDD (10 ou 11 dígitos), opcional;",
             "somente para Consultor Financeiro: registro profissional (ex.: CFP, CEA), string com até 30 "
             "caracteres, obrigatório e único; CNPJ, 14 dígitos, opcional e único; valor mensal da consultoria, "
             "numérico maior ou igual a zero, opcional; especialidade, string com até 120 caracteres, opcional."],
            "O ator preenche os dados e seleciona \"Cadastrar\".",
            "O sistema valida os dados informados.",
            "O sistema armazena o novo usuário associado ao perfil selecionado (Cliente ou Consultor Financeiro).",
            "O sistema envia um e-mail de confirmação de cadastro ao endereço informado.",
            "O sistema redireciona o ator para a tela de Login, exibindo mensagem de sucesso.",
        ],
        figuras=[("03_cadastro.png", "Tela 3 - Cadastro (perfil Consultor Financeiro selecionado)")],
        alternativos=[
            ("E-mail, CPF, registro profissional ou CNPJ já cadastrado", [
                "O sistema destaca o campo e informa que o valor já está em uso, solicitando a correção."]),
            ("Dados inválidos", [
                "O sistema destaca cada campo inválido (CPF inválido, senha fraca, telefone sem DDD, registro "
                "profissional ausente para consultor) com a respectiva mensagem e não armazena o usuário."]),
            ("Senhas não conferem", [
                "O sistema informa que a senha e a confirmação não são idênticas e solicita nova digitação."]),
            ("Desistência", ["O ator seleciona \"Cancelar\"; o caso de uso se encerra e o sistema retorna à Home."]),
        ],
        especiais=["A senha é armazenada apenas como hash (PBKDF2), nunca em texto puro.",
                   "Por se tratar de projeto acadêmico, o e-mail de confirmação é registrado no console do "
                   "servidor em vez de enviado por um servidor de e-mail real."],
        pos=["Usuário cadastrado com o perfil selecionado, caso as regras de validação sejam atendidas."],
    ),
    dict(
        codigo="LOG001", nome="Realizar Login", telas="2 - Login",
        descricao="Autentica um usuário cadastrado (Cliente ou Consultor Financeiro) e o direciona à área "
                  "correspondente ao seu perfil.",
        atores="Visitante (usuário cadastrado ainda não autenticado).",
        pre=["O usuário deve possuir cadastro ativo na plataforma."],
        basico=[
            "O ator acessa a tela de Login a partir da Home.",
            "O sistema solicita e-mail (formato de e-mail, obrigatório) e senha (obrigatório).",
            "O ator informa os dados e seleciona \"Entrar\".",
            "O sistema valida as credenciais e gera um token de acesso para a sessão.",
            "O sistema redireciona o ator para o Dashboard Financeiro, se o perfil for Cliente, ou para o "
            "Dashboard do Consultor, se o perfil for Consultor Financeiro.",
        ],
        figuras=[("02_login.png", "Tela 2 - Login")],
        alternativos=[
            ("Credenciais inválidas", ["O sistema informa que o e-mail ou a senha estão incorretos e solicita nova tentativa."]),
            ("Esqueci minha senha", ["O ator seleciona \"Esqueci minha senha\" e o sistema inicia o caso de uso Recuperar Senha (REC001)."]),
            ("Acesso a página protegida", ["Se o ator tentou acessar uma página que exige login, após autenticar-se é levado de volta a essa página."]),
            ("Logout", ["A qualquer momento, o ator autenticado seleciona \"Sair\"; o sistema invalida o token e retorna à tela de Login."]),
        ],
        especiais=["O token de acesso é enviado em todas as requisições à API no cabeçalho Authorization."],
        pos=["Usuário autenticado e sessão iniciada."],
    ),
    dict(
        codigo="REC001", nome="Recuperar Senha", telas="4 - Esqueci a senha",
        descricao="Permite que um usuário cadastrado redefina o acesso quando não se lembra da senha.",
        atores="Visitante (usuário cadastrado que não se recorda da senha).",
        pre=["O usuário deve possuir cadastro na plataforma."],
        basico=[
            "O ator seleciona \"Esqueci minha senha\" na tela de Login.",
            "O sistema solicita o e-mail cadastrado (formato de e-mail, obrigatório).",
            "O ator informa o e-mail e seleciona \"Enviar\".",
            "O sistema verifica que o e-mail está cadastrado.",
            "O sistema gera uma senha temporária aleatória de 10 caracteres, substitui a senha do usuário, "
            "encerra as sessões abertas e envia a senha temporária para o e-mail informado.",
            "O sistema exibe mensagem de confirmação do envio e o botão \"Ir para o login\".",
        ],
        figuras=[("04_recuperar_senha.png", "Tela 4 - Recuperar senha")],
        alternativos=[
            ("E-mail não cadastrado", ["O sistema informa que o e-mail não está cadastrado na plataforma."]),
        ],
        especiais=["Modo demonstração (projeto acadêmico): sem servidor de e-mail real, a senha temporária "
                   "também é exibida na tela de confirmação. O modo é desativável pela variável de ambiente "
                   "DEMO_EXIBIR_SENHA_TEMPORARIA."],
        pos=["Senha temporária gerada e enviada ao usuário; recomenda-se alterá-la em Perfil e Preferências."],
    ),
    dict(
        codigo="PRF001", nome="Editar Perfil e Preferências", telas="5 - Perfil e Preferências",
        descricao="Permite ao usuário autenticado visualizar e atualizar seus dados cadastrais e alterar a senha.",
        atores="Cliente; Consultor Financeiro.",
        pre=["O ator deve estar autenticado."],
        basico=[
            "O ator seleciona \"Perfil\" no menu.",
            "O sistema exibe os dados do ator: foto de perfil, nome completo, e-mail, telefone e CPF (somente "
            "leitura); para Consultor Financeiro também registro profissional, CNPJ, valor mensal, "
            "especialidade e apresentação.",
            "O ator edita os campos desejados, observando:",
            ["URL da foto de perfil, endereço web válido com até 500 caracteres, opcional;",
             "nome completo, até 150 caracteres; e-mail válido e único; telefone com DDD;",
             "apresentação do consultor, até 500 caracteres (exibida aos clientes na escolha de consultor)."],
            "O ator seleciona \"Salvar alterações\".",
            "O sistema valida e atualiza os dados e exibe mensagem de sucesso.",
        ],
        figuras=[("05_perfil.png", "Tela 5 - Perfil e Preferências")],
        alternativos=[
            ("E-mail, registro profissional ou CNPJ já em uso", ["O sistema informa o conflito e não salva as alterações."]),
            ("Alteração de senha", ["O ator informa senha atual, nova senha e confirmação e seleciona \"Alterar senha\".",
                                    "O sistema verifica a senha atual, valida a nova senha (mínimo 8 caracteres, letras e números) e a confirmação, e atualiza a senha."]),
            ("Desistência", ["O ator navega para outra tela sem salvar; nenhuma alteração é armazenada."]),
        ],
        especiais=["Não aplicável."],
        pos=["Dados cadastrais (e, se for o caso, a senha) atualizados."],
    ),
    dict(
        codigo="DAS001", nome="Consultar Dashboard Financeiro", telas="6 - Dashboard Financeiro",
        descricao="Apresenta ao Cliente a visão consolidada da sua situação financeira.",
        atores="Cliente.",
        pre=["O ator deve estar autenticado com perfil Cliente."],
        basico=[
            "O ator autentica-se ou seleciona \"Dashboard\" no menu.",
            "O sistema exibe os alertas vigentes (gasto elevado, limite excedido, meta vencida).",
            "O sistema exibe os indicadores: receitas, despesas e saldo do mês corrente, saldo acumulado, "
            "patrimônio investido com rentabilidade e score de saúde financeira com a faixa.",
            "O sistema exibe o gráfico de pizza de gastos por categoria do mês, o gráfico de barras de receitas × "
            "despesas dos últimos 6 meses e o gráfico de evolução patrimonial dos últimos 12 meses (valor de "
            "mercado × valor aplicado).",
            "O sistema exibe até 4 metas ativas com barra de progresso.",
            "O sistema exibe o planejamento vigente recebido do consultor (caso de uso PLN002) ou, se não houver, "
            "um quadro com a situação da consultoria e o atalho para a tela de Consultoria, incluindo a "
            "quantidade de mensagens não lidas.",
        ],
        figuras=[("06_dashboard_cliente.png", "Tela 6 - Dashboard Financeiro"),
                 ("06b_dashboard_cliente_alerta.png", "Tela 6 - Dashboard de cliente com alertas de gasto elevado e limites excedidos")],
        alternativos=[
            ("Nenhuma transação registrada", ["O sistema exibe mensagem convidando o ator a registrar a primeira transação (TRN001)."]),
            ("Score indisponível", ["Se o ator tiver menos de 30 dias de histórico, o score é exibido como \"Indisponível\"."]),
        ],
        especiais=["Saldo, totais, progresso, alertas, rentabilidade e score são calculados a cada acesso e não "
                   "são armazenados (atributos derivados do DER)."],
        pos=["Situação financeira consolidada exibida ao Cliente."],
    ),
    dict(
        codigo="TRN001", nome="Registrar Transação", telas="7 - Extrato de Transações",
        descricao="Permite ao Cliente incluir, alterar e excluir receitas e despesas.",
        atores="Cliente.",
        pre=["O ator deve estar autenticado com perfil Cliente."],
        basico=[
            "O ator seleciona \"Nova transação\" no Dashboard ou o botão \"+\" no Extrato.",
            "O sistema exibe o formulário solicitando:",
            ["tipo, Receita ou Despesa, obrigatório (padrão Despesa);",
             "categoria, de acordo com o conceito Categoria de Transação e filtrada pelo tipo, obrigatório;",
             "descrição, string com até 255 caracteres, obrigatório;",
             "valor, numérico com duas casas decimais maior que zero, obrigatório;",
             "data da transação, data válida, obrigatório (padrão: data atual)."],
            "O ator preenche os dados e seleciona \"Salvar\".",
            "O sistema valida os dados, armazena a transação associada ao ator e atualiza a lista do extrato.",
        ],
        figuras=[("07c_form_transacao.png", "Tela 7 - Formulário de nova transação")],
        alternativos=[
            ("Valor inválido", ["O sistema informa que o valor deve ser maior que zero."]),
            ("Edição", ["O ator seleciona o ícone de edição de uma transação; o sistema exibe o formulário preenchido; o ator altera e salva."]),
            ("Exclusão", ["O ator seleciona o ícone de exclusão; o sistema solicita confirmação e, se confirmada, remove a transação."]),
            ("Desistência", ["O ator seleciona \"Cancelar\" ou fecha o formulário; nada é armazenado."]),
        ],
        especiais=["Indicadores, alertas e score que dependem das transações são recalculados no próximo acesso."],
        pos=["Transação incluída, alterada ou excluída."],
    ),
    dict(
        codigo="EXT001", nome="Consultar Extrato de Transações", telas="7 - Extrato de Transações",
        descricao="Permite ao Cliente pesquisar suas transações e visualizar as totalizações por categoria e mês "
                  "(exibição da entidade multidimensional TRANSAÇÃO).",
        atores="Cliente.",
        pre=["O ator deve estar autenticado com perfil Cliente."],
        basico=[
            "O ator seleciona \"Extrato\" no menu.",
            "O sistema exibe, na aba \"Lançamentos\", as transações do ator em ordem de data decrescente, com: data, "
            "descrição, categoria, tipo (cor) e valor, e os totais: quantidade, receitas, despesas e saldo.",
            "O ator pode informar os filtros: data inicial e final; tipo; categoria; valor mínimo e máximo; "
            "texto contido na descrição; e seleciona \"Filtrar\".",
            "O sistema atualiza a lista e os totais de acordo com os filtros.",
            "O ator seleciona a aba \"Resumo por categoria × mês\" e o período (últimos 3, 6 ou 12 meses).",
            "O sistema exibe o gráfico de barras empilhadas de despesas por categoria e mês e a tabela cruzada "
            "categoria × mês com: valores por categoria e mês; total e média mensal de cada categoria; total de "
            "receitas e de despesas de cada mês; saldo de cada mês; e total geral do período.",
        ],
        figuras=[("07_extrato.png", "Tela 7 - Extrato de Transações (aba Lançamentos)"),
                 ("07b_tabela_categoria_mes.png", "Tela 7 - Resumo por categoria × mês com totalizações")],
        alternativos=[
            ("Nenhuma transação encontrada", ["O sistema informa que nenhuma transação corresponde aos filtros."]),
            ("Limpar filtros", ["O ator seleciona \"Limpar\" e o sistema volta a exibir todas as transações."]),
        ],
        especiais=["A tabela cruzada é calculada no servidor por agregação (soma) dos valores agrupados por "
                   "categoria e mês, e atende ao requisito de exibição de entidade multidimensional com "
                   "totalizações.", "O período máximo da tabela é de 36 meses."],
        pos=["Extrato e totalizações exibidos conforme os filtros selecionados."],
    ),
    dict(
        codigo="MET001", nome="Gerenciar Metas Financeiras", telas="8 - Planejador de Metas",
        descricao="Permite ao Cliente criar metas com valor-alvo e prazo, registrar aportes e acompanhar o "
                  "progresso e a economia mensal necessária.",
        atores="Cliente.",
        pre=["O ator deve estar autenticado com perfil Cliente."],
        basico=[
            "O ator seleciona \"Metas\" no menu.",
            "O sistema exibe as metas do ator, cada uma com: nome, estado, percentual e barra de progresso, valor "
            "acumulado e valor-alvo, data-limite, valor faltante, meses restantes e economia mensal necessária.",
            "O ator seleciona \"Nova meta\".",
            "O sistema solicita: nome da meta, string com até 100 caracteres, obrigatório; valor-alvo, numérico "
            "maior que zero, obrigatório; valor já guardado, numérico maior ou igual a zero (padrão 0); "
            "data-limite, posterior à data atual, obrigatório.",
            "Enquanto o ator preenche, o sistema exibe a simulação da economia mensal necessária.",
            "O ator seleciona \"Criar meta\".",
            "O sistema valida e armazena a meta no estado Ativa.",
        ],
        figuras=[("08_metas.png", "Tela 8 - Planejador de Metas"),
                 ("08b_form_meta.png", "Tela 8 - Criação de meta com simulação da economia necessária")],
        alternativos=[
            ("Data-limite inválida", ["O sistema informa que a data-limite deve ser posterior à data atual."]),
            ("Aporte ou retirada", ["O ator seleciona \"Aporte\", escolhe Aporte ou Retirada e informa o valor (maior que zero).",
                                    "O sistema atualiza o valor acumulado; se atingir o valor-alvo, a meta passa a Concluída.",
                                    "Se a retirada for maior que o valor acumulado, o sistema recusa a operação."]),
            ("Edição", ["O ator altera nome, valores ou data-limite e salva."]),
            ("Cancelamento", ["O ator seleciona \"Cancelar\" na meta; ela passa ao estado Cancelada (pode ser reativada)."]),
            ("Exclusão", ["O ator seleciona o ícone de exclusão e confirma; a meta é removida."]),
        ],
        especiais=["Economia mensal necessária = (valor-alvo − valor acumulado) / meses restantes até a data-limite."],
        pos=["Meta criada, alterada, movimentada ou excluída."],
    ),
    dict(
        codigo="INV001", nome="Gerenciar Carteira de Investimentos", telas="9 - Carteira de Investimentos",
        descricao="Permite ao Cliente cadastrar investimentos, registrar seu valor de mercado ao longo do tempo "
                  "e acompanhar evolução patrimonial e rentabilidade.",
        atores="Cliente.",
        pre=["O ator deve estar autenticado com perfil Cliente."],
        basico=[
            "O ator seleciona \"Investimentos\" no menu.",
            "O sistema exibe: total aplicado, valor atual e rentabilidade da carteira; gráfico de evolução "
            "patrimonial de 12 meses; gráfico de distribuição por tipo; e a lista de ativos com tipo, data de "
            "aplicação, valor aplicado, valor atual e rentabilidade.",
            "O ator seleciona \"Novo investimento\".",
            "O sistema solicita: tipo de investimento, conforme o conceito Tipo de Investimento, obrigatório; "
            "nome do ativo, string com até 100 caracteres, obrigatório; valor aplicado, numérico maior que zero, "
            "obrigatório; data da aplicação, não posterior à data atual, obrigatório.",
            "O ator preenche os dados e seleciona \"Cadastrar\".",
            "O sistema valida, armazena o investimento no estado Ativo e atualiza os totais e gráficos.",
        ],
        figuras=[("09_investimentos.png", "Tela 9 - Carteira de Investimentos"),
                 ("09b_form_investimento.png", "Tela 9 - Cadastro de investimento")],
        alternativos=[
            ("Valor ou data inválidos", ["O sistema informa o erro no campo correspondente."]),
            ("Atualizar valor de mercado", ["O ator seleciona o ícone de atualização de um ativo e informa a data de referência (entre a data de aplicação e hoje) e o valor de mercado (maior ou igual a zero).",
                                            "O sistema registra o valor; se já houver registro na mesma data, ele é substituído."]),
            ("Resgate", ["O ator seleciona o ícone de resgate e confirma; o ativo passa ao estado Resgatado e deixa de compor o patrimônio atual."]),
            ("Exclusão", ["O ator seleciona o ícone de exclusão e confirma; o ativo e seu histórico são removidos."]),
        ],
        especiais=["Rentabilidade = (valor atual / valor aplicado − 1) × 100. Não há integração com cotações "
                   "externas: os valores de mercado são informados pelo Cliente."],
        pos=["Investimento cadastrado, atualizado, resgatado ou excluído."],
    ),
    dict(
        codigo="VIN001", nome="Solicitar Consultoria", telas="10 - Chat com Consultor (visão sem vínculo)",
        descricao="Permite ao Cliente escolher um Consultor Financeiro e solicitar a consultoria, criando um "
                  "vínculo pendente.",
        atores="Cliente.",
        pre=["O ator deve estar autenticado com perfil Cliente.",
             "O ator não pode possuir vínculo pendente ou ativo."],
        basico=[
            "O ator seleciona \"Consultoria\" no menu.",
            "O sistema exibe os consultores disponíveis com: nome, registro profissional, especialidade, "
            "apresentação, quantidade de clientes ativos e valor mensal.",
            "O ator pode filtrar a lista digitando parte do nome ou da especialidade.",
            "O ator seleciona \"Solicitar consultoria\" em um consultor.",
            "O sistema solicita confirmação, informando o valor mensal.",
            "O ator confirma.",
            "O sistema cria o vínculo no estado Pendente, registrando o valor mensal vigente do consultor, e "
            "exibe a mensagem de aguardo da resposta.",
        ],
        figuras=[("10b_encontrar_consultor.png", "Tela 10 - Escolha de consultor (cliente sem vínculo)")],
        alternativos=[
            ("Cliente já possui vínculo", ["O sistema não exibe a lista e mostra a consultoria em andamento; uma nova solicitação é recusada pela API."]),
            ("Cancelar solicitação", ["Com o vínculo pendente, o ator seleciona \"Cancelar solicitação\" e confirma; o vínculo passa a Encerrado."]),
            ("Encerrar consultoria", ["Com o vínculo ativo, o ator seleciona \"Encerrar consultoria\" e confirma; o vínculo passa a Encerrado, com data de encerramento."]),
        ],
        especiais=["Regra de integridade: no máximo um vínculo pendente ou ativo por cliente (índice único parcial no banco)."],
        pos=["Vínculo de consultoria criado no estado Pendente (ou encerrado, nos fluxos alternativos)."],
    ),
    dict(
        codigo="VIN002", nome="Responder Solicitação de Consultoria", telas="11 - Dashboard do Consultor",
        descricao="Permite ao Consultor Financeiro aceitar ou recusar pedidos de consultoria.",
        atores="Consultor Financeiro.",
        pre=["O ator deve estar autenticado com perfil Consultor Financeiro.",
             "Deve existir vínculo pendente destinado ao ator."],
        basico=[
            "O ator acessa o Dashboard do Consultor.",
            "O sistema lista os novos pedidos com: nome do cliente, data da solicitação e valor mensal.",
            "O ator seleciona \"Aceitar\" em um pedido.",
            "O sistema altera o vínculo para Ativo, registra a data de início e atualiza indicadores e o Painel de Clientes.",
        ],
        figuras=[],
        alternativos=[
            ("Recusar", ["O ator seleciona o botão de recusa e confirma; o vínculo passa ao estado Recusado."]),
        ],
        especiais=["Somente o consultor do vínculo pode aceitá-lo ou recusá-lo."],
        pos=["Vínculo ativo (cliente passa a ser atendido) ou recusado."],
    ),
    dict(
        codigo="CHT001", nome="Trocar Mensagens", telas="10 - Chat com Consultor",
        descricao="Permite a troca de mensagens entre Cliente e Consultor Financeiro vinculados.",
        atores="Cliente; Consultor Financeiro.",
        pre=["O ator deve estar autenticado.",
             "Deve existir vínculo de consultoria ativo entre as partes."],
        basico=[
            "O Cliente seleciona \"Consultoria\" no menu; o Consultor seleciona o ícone de chat no Painel de "
            "Clientes ou \"Chat\" na Análise de Perfil.",
            "O sistema exibe o histórico de mensagens, em ordem cronológica, com remetente, conteúdo, data/hora e "
            "indicação de leitura, e marca como lidas as mensagens recebidas.",
            "O ator digita a mensagem, string com até 1000 caracteres, e seleciona \"Enviar\".",
            "O sistema armazena a mensagem e a exibe na conversa.",
            "O sistema atualiza a conversa automaticamente a cada 4 segundos, exibindo novas mensagens da outra "
            "parte; o destinatário vê a quantidade de mensagens não lidas no dashboard e no painel.",
        ],
        figuras=[("10_chat_cliente.png", "Tela 10 - Chat com Consultor (visão do cliente)"),
                 ("10c_chat_consultor.png", "Tela 10 - Chat (visão do consultor)")],
        alternativos=[
            ("Mensagem vazia", ["O botão \"Enviar\" permanece desabilitado e a API recusa conteúdo vazio."]),
            ("Vínculo não ativo", ["O histórico é exibido somente para leitura e o envio é bloqueado."]),
        ],
        especiais=["A atualização é feita por consultas periódicas à API (polling), solução adequada ao escopo "
                   "do projeto em substituição a WebSockets."],
        pos=["Mensagem armazenada e disponibilizada ao destinatário."],
    ),
    dict(
        codigo="DCO001", nome="Consultar Dashboard do Consultor", telas="11 - Dashboard do Consultor",
        descricao="Apresenta ao Consultor Financeiro os indicadores gerenciais da sua consultoria.",
        atores="Consultor Financeiro.",
        pre=["O ator deve estar autenticado com perfil Consultor Financeiro."],
        basico=[
            "O ator autentica-se ou seleciona \"Dashboard\" no menu.",
            "O sistema exibe os indicadores: clientes ativos (e novos no mês), faturamento do mês, novos pedidos, "
            "clientes com alerta, score médio dos clientes, clientes engajados, mensagens não lidas e "
            "planejamentos enviados.",
            "O sistema exibe a lista de novos pedidos de consultoria (caso de uso VIN002).",
            "O sistema exibe o gráfico de faturamento dos últimos 6 meses e o gráfico de score por cliente.",
        ],
        figuras=[("11_dashboard_consultor.png", "Tela 11 - Dashboard do Consultor")],
        alternativos=[("Sem clientes", ["Os indicadores são exibidos zerados e os gráficos informam a ausência de dados."])],
        especiais=["Faturamento de um mês = soma dos valores mensais dos vínculos que estavam ativos naquele mês."],
        pos=["Indicadores da consultoria exibidos."],
    ),
    dict(
        codigo="PCL001", nome="Consultar Painel de Clientes", telas="12 - Painel de Clientes",
        descricao="Exibe ao Consultor Financeiro a lista de clientes atendidos, destacando alertas e engajamento.",
        atores="Consultor Financeiro.",
        pre=["O ator deve estar autenticado com perfil Consultor Financeiro."],
        basico=[
            "O ator seleciona \"Clientes\" no menu.",
            "O sistema exibe os clientes com vínculo ativo, contendo: nome e e-mail, status de engajamento, data "
            "da última interação, saldo do mês, score, alertas e mensagens não lidas; clientes com alerta "
            "aparecem primeiro e os com gasto elevado são destacados em vermelho.",
            "O ator pode buscar pelo nome e marcar \"Somente clientes com alerta\".",
            "O ator seleciona um cliente para acessar a Análise de Perfil (ANL001) ou o ícone de chat (CHT001).",
        ],
        figuras=[("12_painel_clientes.png", "Tela 12 - Painel de Clientes")],
        alternativos=[("Nenhum cliente vinculado", ["O sistema informa que ainda não há clientes vinculados à consultoria."])],
        especiais=["Regras de alerta e engajamento conforme o Dicionário de Conceitos."],
        pos=["Lista de clientes vinculados exibida."],
    ),
    dict(
        codigo="ANL001", nome="Realizar Análise de Perfil do Cliente", telas="13 - Análise de Perfil",
        descricao="Exibe ao Consultor Financeiro o raio-x financeiro completo de um cliente.",
        atores="Consultor Financeiro.",
        pre=["O ator deve estar autenticado com perfil Consultor Financeiro.",
             "O cliente selecionado deve possuir vínculo ativo com o ator."],
        basico=[
            "O ator seleciona um cliente no Painel de Clientes.",
            "O sistema exibe a tela Análise de Perfil contendo:",
            ["dados do cliente, data de início da consultoria, engajamento e alertas;",
             "score de saúde financeira com os três componentes;",
             "receitas × despesas dos últimos 12 meses;",
             "padrões de consumo identificados (maior categoria de gasto, maior variação entre trimestres, média mensal de despesas);",
             "histórico de gastos por categoria (12 meses) em gráfico e na tabela categoria × mês com totalizações;",
             "metas ativas com progresso; carteira de investimentos por tipo; planejamento vigente comparado aos gastos do mês."],
            "O ator pode seguir para Chat (CHT001), Relatório (REL001) ou Criar planejamento (PLN001).",
        ],
        figuras=[("13_analise_perfil.png", "Tela 13 - Análise de Perfil")],
        alternativos=[
            ("Dados insuficientes para o score", ["Com menos de 30 dias de transações, o sistema informa que o score ainda não pode ser calculado."]),
            ("Cliente sem vínculo ativo", ["A API recusa o acesso e o sistema exibe mensagem de erro."]),
        ],
        especiais=["O score é recalculado a cada acesso, refletindo sempre as transações mais recentes."],
        pos=["Raio-x financeiro do cliente exibido."],
    ),
    dict(
        codigo="PLN001", nome="Criar Planejamento Financeiro", telas="14 - Criador de Planejamento",
        descricao="Permite ao Consultor montar um plano de gastos com limites mensais por categoria e enviá-lo ao cliente.",
        atores="Consultor Financeiro.",
        pre=["O ator deve estar autenticado com perfil Consultor Financeiro.",
             "O cliente deve possuir vínculo ativo com o ator."],
        basico=[
            "O ator seleciona \"Criar planejamento\" na Análise de Perfil.",
            "O sistema exibe, para cada categoria de despesa, a média dos últimos 3 meses, o gasto do mês atual e "
            "o campo de limite mensal (numérico maior ou igual a zero; em branco = sem limite), preenchido com "
            "a versão vigente, se houver, além do histórico de versões enviadas.",
            "O ator informa os limites (ou seleciona \"Sugerir\", que preenche cada limite com a média − 10%).",
            "O sistema exibe o total dos limites e o percentual da renda média do cliente.",
            "O ator informa as observações, string com até 500 caracteres, opcional, e seleciona \"Enviar recomendação\".",
            "O sistema armazena o planejamento como nova versão (número sequencial) no estado Enviado, com um "
            "limite por categoria, e marca a versão anterior como Substituída.",
            "O cliente passa a ver o planejamento como \"Novo\" no seu Dashboard.",
        ],
        figuras=[("14_criador_planejamento.png", "Tela 14 - Criador de Planejamento")],
        alternativos=[
            ("Atualização de planejamento já enviado", ["O botão passa a \"Atualizar (enviar versão N)\"; o envio gera nova versão, mantendo o histórico."]),
            ("Nenhum limite informado", ["O botão de envio permanece desabilitado."]),
            ("Limite negativo", ["O sistema informa que os limites devem ser maiores ou iguais a zero."]),
        ],
        especiais=["Cada planejamento possui no máximo um limite por categoria (restrição única no banco)."],
        pos=["Planejamento criado e disponibilizado ao cliente."],
    ),
    dict(
        codigo="PLN002", nome="Visualizar Planejamento Recebido", telas="6 - Dashboard Financeiro; 10 - Chat",
        descricao="Permite ao Cliente acompanhar o planejamento enviado pelo consultor, comparando limites e gastos do mês.",
        atores="Cliente.",
        pre=["O ator deve estar autenticado com perfil Cliente.",
             "Deve existir planejamento vigente em vínculo ativo."],
        basico=[
            "O ator acessa o Dashboard Financeiro.",
            "O sistema exibe o quadro \"Planejamento recomendado\" com: versão, estado (\"Novo\" se ainda não "
            "visualizado), consultor, data, observações e, para cada categoria, o gasto do mês sobre o limite com "
            "barra verde (até 80%), amarela (acima de 80%) ou vermelha (excedido).",
            "O ator seleciona \"Marcar como visualizado\".",
            "O sistema altera o estado da versão para Visualizado.",
        ],
        figuras=[],
        alternativos=[("Histórico de versões", ["Na tela de Consultoria, o ator consulta todas as versões recebidas e qual está vigente."])],
        especiais=["Limites excedidos geram alerta no Dashboard do cliente e no Painel de Clientes do consultor."],
        pos=["Planejamento exibido e, se confirmado, marcado como visualizado."],
    ),
    dict(
        codigo="REL001", nome="Gerar Relatório de Evolução Patrimonial", telas="15 - Central de Relatórios",
        descricao="Permite ao Consultor gerar o relatório de evolução patrimonial e análise de investimentos de "
                  "um cliente e exportá-lo em PDF.",
        atores="Consultor Financeiro.",
        pre=["O ator deve estar autenticado com perfil Consultor Financeiro.",
             "O cliente deve possuir vínculo ativo com o ator."],
        basico=[
            "O ator seleciona \"Relatórios\" no menu ou \"Relatório\" na Análise de Perfil.",
            "O sistema solicita: cliente, dentre os clientes ativos, obrigatório; data inicial e data final, "
            "obrigatórias (padrão: últimos 12 meses).",
            "O ator seleciona \"Gerar relatório\".",
            "O sistema consolida e exibe a prévia com: cabeçalho (cliente, período, consultor, data de geração); "
            "receitas, despesas e saldo do período; patrimônio investido e sua variação; score; gráficos de "
            "evolução patrimonial e de receitas × despesas; rentabilidade por ativo; metas; e a tabela "
            "categoria × mês.",
            "O ator seleciona \"Exportar em PDF\".",
            "O sistema abre a impressão do navegador com layout próprio para impressão, e o ator escolhe "
            "\"Salvar como PDF\".",
        ],
        figuras=[("15_relatorio.png", "Tela 15 - Central de Relatórios com prévia do relatório")],
        alternativos=[
            ("Período sem dados", ["O sistema informa a ausência de transações no período e sugere outro período."]),
            ("Período inválido", ["Data final anterior à inicial ou período superior a 36 meses: o sistema informa o erro."]),
        ],
        especiais=["A geração não deve exceder 10 segundos para períodos de até 12 meses (nos testes, menos de 1 segundo)."],
        pos=["Relatório exibido e disponível para exportação em PDF."],
    ),
    dict(
        codigo="ACE001", nome="Bloquear Acesso Indevido", telas="16 - Erro 404 / Bloqueio",
        descricao="Impede que um usuário acesse funcionalidades de outro perfil ou endereços inexistentes, "
                  "com redirecionamento amigável.",
        atores="Cliente; Consultor Financeiro; Visitante.",
        pre=["Nenhuma pré-condição especial é requerida."],
        basico=[
            "O ator autenticado acessa um endereço exclusivo do outro perfil (ex.: Cliente acessa /consultor).",
            "O sistema exibe a tela \"Acesso restrito\" informando o perfil do ator e o perfil exigido.",
            "O ator seleciona \"Voltar para minha área\" e o sistema o leva ao seu dashboard.",
        ],
        figuras=[("16_bloqueio.png", "Tela 16 - Bloqueio de acesso"), ("16b_404.png", "Tela 16 - Página não encontrada (404)")],
        alternativos=[
            ("Endereço inexistente", ["O sistema exibe \"Página não encontrada\" com o link para a página inicial ou a área do ator."]),
            ("Visitante em página protegida", ["O sistema redireciona para o Login e, após a autenticação, retorna à página solicitada."]),
        ],
        especiais=["A API também aplica o controle: requisições sem token recebem 401 e requisições de perfil "
                   "incorreto ou sem vínculo recebem 403."],
        pos=["Acesso indevido impedido."],
    ),
]
