-- =====================================================================
-- Plataforma Integrada de Finanças Pessoais e Consultoria de Investimentos
-- PMR3304 - Sistemas de Informação - 2026
-- Modelo físico (versão 2.0 - entrega final)
--
-- Script em dialeto MySQL, compatível com importação no DBDesigner /
-- dbdesigner.net. No sistema, as tabelas são criadas pelas migrações do
-- Django (SQLite), com os mesmos nomes de tabelas e colunas; as chaves
-- estrangeiras recebem o sufixo "_id" no Django (ex.: cliente_id).
-- =====================================================================

-- ------------------------------------------------------------ IDENTIDADE
CREATE TABLE usuario (
  id_usuario        BIGINT       NOT NULL AUTO_INCREMENT,
  nome_completo     VARCHAR(150) NOT NULL,
  email             VARCHAR(255) NOT NULL,
  cpf               CHAR(11)     NULL,
  senha_hash        VARCHAR(128) NOT NULL,
  telefone          VARCHAR(20)  NULL,
  foto_perfil_url   VARCHAR(500) NULL,
  status_cadastro   VARCHAR(20)  NOT NULL DEFAULT 'ativo',
  criado_em         DATETIME     NOT NULL,
  PRIMARY KEY (id_usuario),
  UNIQUE KEY uq_usuario_email (email),
  UNIQUE KEY uq_usuario_cpf (cpf)
);

CREATE TABLE cliente (
  id_usuario        BIGINT       NOT NULL,
  PRIMARY KEY (id_usuario),
  CONSTRAINT fk_cliente_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario) ON DELETE CASCADE
);

CREATE TABLE consultor (
  id_usuario            BIGINT        NOT NULL,
  registro_profissional VARCHAR(30)   NOT NULL,
  cnpj                  CHAR(14)      NULL,
  especialidade         VARCHAR(120)  NULL,
  biografia             VARCHAR(500)  NULL,
  valor_mensal          DECIMAL(10,2) NOT NULL DEFAULT 0,
  PRIMARY KEY (id_usuario),
  UNIQUE KEY uq_consultor_registro (registro_profissional),
  UNIQUE KEY uq_consultor_cnpj (cnpj),
  CONSTRAINT fk_consultor_usuario FOREIGN KEY (id_usuario) REFERENCES usuario (id_usuario) ON DELETE CASCADE
);

-- ------------------------------------------------------------ DOMÍNIOS
CREATE TABLE categoria_transacao (
  id_categoria  SMALLINT    NOT NULL AUTO_INCREMENT,
  nome          VARCHAR(60) NOT NULL,
  tipo          VARCHAR(10) NOT NULL,          -- 'receita' | 'despesa'
  ativa         BOOLEAN     NOT NULL DEFAULT TRUE,
  PRIMARY KEY (id_categoria),
  UNIQUE KEY uq_categoria_nome (nome)
);

CREATE TABLE tipo_investimento (
  id_tipo  SMALLINT    NOT NULL AUTO_INCREMENT,
  nome     VARCHAR(60) NOT NULL,
  ativo    BOOLEAN     NOT NULL DEFAULT TRUE,
  PRIMARY KEY (id_tipo),
  UNIQUE KEY uq_tipo_nome (nome)
);

-- ------------------------------------------------------------ FINANÇAS
-- Entidade multidimensional: fato "valor" analisado por
-- cliente x categoria (tipo) x tempo (mês/ano de data_transacao).
CREATE TABLE transacao (
  id_transacao    BIGINT        NOT NULL AUTO_INCREMENT,
  id_cliente      BIGINT        NOT NULL,
  id_categoria    SMALLINT      NOT NULL,
  descricao       VARCHAR(255)  NOT NULL,
  valor           DECIMAL(14,2) NOT NULL,      -- > 0
  data_transacao  DATE          NOT NULL,
  criado_em       DATETIME      NOT NULL,
  PRIMARY KEY (id_transacao),
  KEY ix_transacao_cliente_data (id_cliente, data_transacao),
  CONSTRAINT fk_transacao_cliente FOREIGN KEY (id_cliente) REFERENCES cliente (id_usuario) ON DELETE CASCADE,
  CONSTRAINT fk_transacao_categoria FOREIGN KEY (id_categoria) REFERENCES categoria_transacao (id_categoria)
);

CREATE TABLE meta_financeira (
  id_meta          BIGINT        NOT NULL AUTO_INCREMENT,
  id_cliente       BIGINT        NOT NULL,
  nome             VARCHAR(100)  NOT NULL,
  valor_alvo       DECIMAL(14,2) NOT NULL,     -- > 0
  valor_acumulado  DECIMAL(14,2) NOT NULL DEFAULT 0,
  data_limite      DATE          NOT NULL,
  status           VARCHAR(20)   NOT NULL DEFAULT 'ativa',  -- ativa | concluida | cancelada
  criado_em        DATETIME      NOT NULL,
  PRIMARY KEY (id_meta),
  CONSTRAINT fk_meta_cliente FOREIGN KEY (id_cliente) REFERENCES cliente (id_usuario) ON DELETE CASCADE
);

CREATE TABLE investimento (
  id_investimento  BIGINT        NOT NULL AUTO_INCREMENT,
  id_cliente       BIGINT        NOT NULL,
  id_tipo          SMALLINT      NOT NULL,
  nome_ativo       VARCHAR(100)  NOT NULL,
  valor_aplicado   DECIMAL(14,2) NOT NULL,     -- > 0
  data_aplicacao   DATE          NOT NULL,
  status           VARCHAR(20)   NOT NULL DEFAULT 'ativo',  -- ativo | resgatado
  PRIMARY KEY (id_investimento),
  CONSTRAINT fk_investimento_cliente FOREIGN KEY (id_cliente) REFERENCES cliente (id_usuario) ON DELETE CASCADE,
  CONSTRAINT fk_investimento_tipo FOREIGN KEY (id_tipo) REFERENCES tipo_investimento (id_tipo)
);

CREATE TABLE historico_investimento (
  id_historico     BIGINT        NOT NULL AUTO_INCREMENT,
  id_investimento  BIGINT        NOT NULL,
  data_referencia  DATE          NOT NULL,
  valor_mercado    DECIMAL(14,2) NOT NULL,     -- >= 0
  PRIMARY KEY (id_historico),
  UNIQUE KEY uq_historico_inv_data (id_investimento, data_referencia),
  CONSTRAINT fk_historico_investimento FOREIGN KEY (id_investimento) REFERENCES investimento (id_investimento) ON DELETE CASCADE
);

-- ------------------------------------------------------------ CONSULTORIA
-- Entidade associativa da relação n:n CLIENTE x CONSULTOR.
CREATE TABLE vinculo_consultoria (
  id_vinculo     BIGINT        NOT NULL AUTO_INCREMENT,
  id_cliente     BIGINT        NOT NULL,
  id_consultor   BIGINT        NOT NULL,
  status         VARCHAR(20)   NOT NULL DEFAULT 'pendente', -- pendente | ativo | recusado | encerrado
  valor_mensal   DECIMAL(10,2) NOT NULL DEFAULT 0,
  solicitado_em  DATETIME      NOT NULL,
  iniciado_em    DATETIME      NULL,
  encerrado_em   DATETIME      NULL,
  PRIMARY KEY (id_vinculo),
  CONSTRAINT fk_vinculo_cliente FOREIGN KEY (id_cliente) REFERENCES cliente (id_usuario) ON DELETE CASCADE,
  CONSTRAINT fk_vinculo_consultor FOREIGN KEY (id_consultor) REFERENCES consultor (id_usuario) ON DELETE CASCADE
);
-- Regra: no máximo um vínculo pendente/ativo por cliente
-- (no Django/SQLite: índice único parcial uq_vinculo_aberto_por_cliente).

CREATE TABLE mensagem (
  id_mensagem   BIGINT        NOT NULL AUTO_INCREMENT,
  id_vinculo    BIGINT        NOT NULL,
  id_remetente  BIGINT        NOT NULL,
  conteudo      VARCHAR(1000) NOT NULL,
  enviada_em    DATETIME      NOT NULL,
  lida_em       DATETIME      NULL,
  PRIMARY KEY (id_mensagem),
  CONSTRAINT fk_mensagem_vinculo FOREIGN KEY (id_vinculo) REFERENCES vinculo_consultoria (id_vinculo) ON DELETE CASCADE,
  CONSTRAINT fk_mensagem_remetente FOREIGN KEY (id_remetente) REFERENCES usuario (id_usuario) ON DELETE CASCADE
);

CREATE TABLE planejamento (
  id_planejamento  BIGINT       NOT NULL AUTO_INCREMENT,
  id_vinculo       BIGINT       NOT NULL,
  numero_versao    INT          NOT NULL,
  observacoes      VARCHAR(500) NULL,
  status           VARCHAR(20)  NOT NULL DEFAULT 'enviado', -- enviado | visualizado | substituido
  criado_em        DATETIME     NOT NULL,
  PRIMARY KEY (id_planejamento),
  UNIQUE KEY uq_planejamento_versao (id_vinculo, numero_versao),
  CONSTRAINT fk_planejamento_vinculo FOREIGN KEY (id_vinculo) REFERENCES vinculo_consultoria (id_vinculo) ON DELETE CASCADE
);

-- Entidade associativa da relação n:n PLANEJAMENTO x CATEGORIA_TRANSACAO.
CREATE TABLE limite_orcamentario (
  id_limite            BIGINT        NOT NULL AUTO_INCREMENT,
  id_planejamento      BIGINT        NOT NULL,
  id_categoria         SMALLINT      NOT NULL,
  valor_limite_mensal  DECIMAL(14,2) NOT NULL,  -- >= 0
  PRIMARY KEY (id_limite),
  UNIQUE KEY uq_limite_categoria (id_planejamento, id_categoria),
  CONSTRAINT fk_limite_planejamento FOREIGN KEY (id_planejamento) REFERENCES planejamento (id_planejamento) ON DELETE CASCADE,
  CONSTRAINT fk_limite_categoria FOREIGN KEY (id_categoria) REFERENCES categoria_transacao (id_categoria)
);

-- ------------------------------------------------------------ DADOS DE DOMÍNIO
INSERT INTO categoria_transacao (nome, tipo) VALUES
  ('Salário','receita'), ('Renda Extra','receita'), ('Outras Receitas','receita'),
  ('Alimentação','despesa'), ('Moradia','despesa'), ('Transporte','despesa'), ('Saúde','despesa'),
  ('Educação','despesa'), ('Lazer','despesa'), ('Outras Despesas','despesa');
INSERT INTO tipo_investimento (nome) VALUES ('Ação'), ('Fundo de Investimento'), ('Renda Fixa'), ('Poupança');
