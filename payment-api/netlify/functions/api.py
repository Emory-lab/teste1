import os
import sys
import json
import logging
from urllib.parse import parse_qs

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))

# Desabilitar todos os logs
logging.getLogger().disabled = True
logging.disable(logging.CRITICAL)

def handler(event, context):
    """
    Handler principal para Netlify Functions
    Processa todas as requisições da API de forma anônima
    """
    try:
        # Importar a aplicação Flask
        from src.main import app as flask_app
        from src.middleware.security import disable_all_logging
        
        # Garantir que logs estejam desabilitados
        disable_all_logging()
        
        # Extrair informações da requisição
        http_method = event.get('httpMethod', 'GET')
        path = event.get('path', '/')
        query_params = event.get('queryStringParameters') or {}
        headers = event.get('headers', {})
        body = event.get('body', '')
        
        # Remover o prefixo /.netlify/functions/api do path
        if path.startswith('/.netlify/functions/api'):
            path = path.replace('/.netlify/functions/api', '')
        
        # Se o path estiver vazio, definir como /
        if not path or path == '':
            path = '/'
            
        # Adicionar prefixo /api se não estiver presente
        if not path.startswith('/api'):
            path = '/api' + path
        
        # Criar contexto de teste para Flask
        with flask_app.test_client() as client:
            # Fazer requisição para Flask
            if http_method == 'GET':
                response = client.get(path, query_string=query_params, headers=headers)
            elif http_method == 'POST':
                response = client.post(path, data=body, headers=headers, content_type=headers.get('content-type', 'application/json'))
            elif http_method == 'OPTIONS':
                response = client.options(path, headers=headers)
            else:
                response = client.open(method=http_method, path=path, data=body, headers=headers)
            
            # Preparar resposta
            response_headers = {
                'Content-Type': response.content_type,
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                'Access-Control-Allow-Headers': 'Content-Type, Authorization'
            }
            
            # Adicionar headers de segurança
            response_headers.update({
                'X-Content-Type-Options': 'nosniff',
                'X-Frame-Options': 'DENY',
                'X-XSS-Protection': '1; mode=block',
                'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
                'Referrer-Policy': 'no-referrer',
                'Cache-Control': 'no-cache, no-store, must-revalidate',
                'Pragma': 'no-cache',
                'Expires': '0'
            })
            
            # Adicionar headers customizados da resposta Flask
            for key, value in response.headers:
                if key not in response_headers:
                    response_headers[key] = value
            
            return {
                'statusCode': response.status_code,
                'headers': response_headers,
                'body': response.get_data(as_text=True)
            }
            
    except Exception as e:
        # Não logar a exceção para manter anonimato
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
                'Access-Control-Allow-Headers': 'Content-Type, Authorization'
            },
            'body': json.dumps({
                'success': False,
                'error': 'Erro interno do servidor'
            })
        }

# Para compatibilidade com diferentes versões do Netlify
def main(event, context):
    return handler(event, context)
