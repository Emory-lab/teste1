# 🔒 API de Pagamento Anônima - PagFlex

Uma API completa para processamento de pagamentos com cartão de crédito usando o gateway PagFlex, desenvolvida com foco total em **privacidade e anonimato**.

## ✨ Características

- **100% Anônima**: Nenhum dado sensível é logado (IP, localização, etc.)
- **Sem Rastreamento**: Implementa medidas para evitar qualquer tipo de rastreamento
- **Segurança Máxima**: Headers de segurança e middleware de proteção
- **Pronta para Netlify**: Configurada para deploy em Netlify Functions
- **Interface de Teste**: Formulário completo para testar a API
- **Gateway PagFlex**: Integração completa com criptografia de cartão

## 🚀 Deploy no Netlify

### Método 1: Deploy via Git (Recomendado)

1. **Faça upload do projeto para um repositório Git** (GitHub, GitLab, etc.)

2. **Conecte ao Netlify**:
   - Acesse [netlify.com](https://netlify.com)
   - Clique em "New site from Git"
   - Conecte seu repositório

3. **Configurações de Build**:
   - Build command: `echo 'Build complete'`
   - Publish directory: `src/static`
   - Functions directory: `netlify/functions`

4. **Variáveis de Ambiente** (opcional):
   - Adicione suas chaves API se necessário

### Método 2: Deploy Manual

1. **Compacte o projeto**:
   ```bash
   zip -r payment-api.zip . -x "venv/*" ".git/*" "__pycache__/*"
   ```

2. **Upload no Netlify**:
   - Acesse [netlify.com](https://netlify.com)
   - Arraste o arquivo ZIP para a área de deploy

## 🛠️ Desenvolvimento Local

### Pré-requisitos

- Python 3.11+
- pip

### Instalação

```bash
# Clone o projeto
git clone <seu-repositorio>
cd payment-api

# Ative o ambiente virtual
source venv/bin/activate

# Instale dependências
pip install -r requirements.txt

# Execute o servidor
python src/main.py
```

A API estará disponível em `http://localhost:5000`

## 📡 Endpoints da API

### POST /api/process-payment

Processa pagamento com cartão de crédito.

**Payload:**
```json
{
  "amount": 1000,
  "token": "token_criptografado_pagflex",
  "description": "Descrição opcional",
  "orderId": "ID_opcional_do_pedido"
}
```

**Resposta de Sucesso:**
```json
{
  "success": true,
  "transaction_id": "txn_123456",
  "status": "approved",
  "amount": 1000,
  "data": { ... }
}
```

**Resposta de Erro:**
```json
{
  "success": false,
  "error": "Descrição do erro",
  "details": { ... }
}
```

### GET /api/health

Verifica se a API está funcionando.

**Resposta:**
```json
{
  "status": "healthy",
  "service": "payment-api"
}
```

## 🔐 Segurança e Privacidade

### Medidas de Anonimato

- **Logs Desabilitados**: Todos os tipos de log estão completamente desabilitados
- **Headers Sensíveis**: Headers que podem identificar usuários são ignorados
- **Sem Armazenamento**: Nenhum dado é armazenado localmente
- **Middleware de Segurança**: Proteção contra rastreamento e identificação

### Headers de Segurança

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security: max-age=31536000`
- `Referrer-Policy: no-referrer`
- `Cache-Control: no-cache, no-store, must-revalidate`

### CORS

A API permite requisições de qualquer origem (`Access-Control-Allow-Origin: *`) para máxima compatibilidade.

## 💳 Integração com PagFlex

### Frontend (JavaScript)

```javascript
// Inicializar PagFlex
await PagFlex.setPublicKey("sua_chave_publica");

// Criptografar dados do cartão
const cardData = {
  number: "1234567890123456",
  holderName: "João Silva",
  expMonth: 12,
  expYear: 2025,
  cvv: "123"
};

const token = await PagFlex.encrypt(cardData);

// Enviar para API
const response = await fetch('/api/process-payment', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    amount: 1000,
    token: token
  })
});
```

### Chaves de API

As chaves do PagFlex estão configuradas no arquivo `src/routes/payment.py`:

- **Chave Pública**: `pk_Lb36FpUkSiXw24roWxzJ6jofpb2MvV8A9y8ecIyPZWwRsCKC`
- **Chave Privada**: `sk_8zwofVumfAPF1HlLoq3VoKrecvUlQ17JR8b2Nos9XdBUPtS-`

## 📁 Estrutura do Projeto

```
payment-api/
├── src/
│   ├── static/
│   │   └── index.html          # Interface de teste
│   ├── routes/
│   │   ├── payment.py          # Rotas de pagamento
│   │   └── user.py             # Rotas de usuário (template)
│   ├── middleware/
│   │   └── security.py         # Middleware de segurança
│   ├── models/
│   │   └── user.py             # Modelos (template)
│   └── main.py                 # Aplicação principal
├── netlify/
│   └── functions/
│       └── api.py              # Função para Netlify
├── venv/                       # Ambiente virtual
├── netlify.toml                # Configuração Netlify
├── requirements.txt            # Dependências
└── README.md                   # Esta documentação
```

## 🧪 Testando a API

1. **Acesse a interface**: `http://localhost:5000` (local) ou sua URL do Netlify
2. **Preencha o formulário** com dados de teste
3. **Clique em "Processar Pagamento"**
4. **Verifique a resposta** na interface

### Dados de Teste

- **Valor**: 1000 (R$ 10,00)
- **Número do Cartão**: 1234 5678 9012 3456
- **Nome**: João Silva
- **Mês/Ano**: 12/2025
- **CVV**: 123

## ⚠️ Importante

- Esta API foi desenvolvida para **máximo anonimato e privacidade**
- **Nenhum dado sensível é logado ou armazenado**
- Ideal para processamento de pagamentos que requer **total discrição**
- Todas as transações são processadas diretamente pelo gateway PagFlex

## 🆘 Suporte

Se encontrar algum problema:

1. Verifique se todas as dependências estão instaladas
2. Confirme se as chaves do PagFlex estão corretas
3. Teste localmente antes do deploy
4. Verifique os logs do Netlify (se necessário)

## 📄 Licença

Este projeto é fornecido "como está" para fins educacionais e de desenvolvimento. Use por sua própria conta e risco.

