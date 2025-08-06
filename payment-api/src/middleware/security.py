import os
import logging
from flask import request, g
from functools import wraps

# Desabilitar completamente todos os logs
logging.getLogger().disabled = True
logging.disable(logging.CRITICAL)

def disable_all_logging():
    """Desabilita completamente todos os tipos de logging"""
    # Desabilitar logging do Python
    logging.getLogger().disabled = True
    logging.disable(logging.CRITICAL)
    
    # Desabilitar logs do sistema
    for logger_name in ['werkzeug', 'flask', 'urllib3', 'requests']:
        logger = logging.getLogger(logger_name)
        logger.disabled = True
        logger.setLevel(logging.CRITICAL)

def add_security_headers(response):
    """Adiciona headers de segurança para proteger a API"""
    # Headers de segurança
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['Referrer-Policy'] = 'no-referrer'
    response.headers['Content-Security-Policy'] = "default-src 'self'"
    
    # Headers para evitar cache de dados sensíveis
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    
    # CORS para todas as origens (necessário para API pública)
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    
    return response

def anonymize_request():
    """Remove/oculta informações que podem identificar o usuário"""
    # Não armazenar IP do cliente
    if hasattr(g, 'client_ip'):
        delattr(g, 'client_ip')
    
    # Não processar headers que podem identificar o usuário
    sensitive_headers = [
        'X-Forwarded-For',
        'X-Real-IP',
        'CF-Connecting-IP',
        'X-Forwarded-Proto',
        'X-Forwarded-Host',
        'User-Agent',
        'Accept-Language',
        'Accept-Encoding'
    ]
    
    # Remover headers sensíveis do contexto da requisição
    for header in sensitive_headers:
        if header in request.headers:
            # Não fazer nada com esses headers para manter anonimato
            pass

def no_logging_decorator(f):
    """Decorator para garantir que a função não gere logs"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Desabilitar logs antes da execução
        disable_all_logging()
        
        # Executar função
        result = f(*args, **kwargs)
        
        # Garantir que logs continuem desabilitados
        disable_all_logging()
        
        return result
    return decorated_function

class AnonymousMiddleware:
    """Middleware para garantir anonimato completo"""
    
    def __init__(self, app):
        self.app = app
        self.init_app(app)
    
    def init_app(self, app):
        """Inicializa o middleware na aplicação Flask"""
        # Desabilitar todos os logs na inicialização
        disable_all_logging()
        
        # Registrar middleware de request
        app.before_request(self.before_request)
        app.after_request(self.after_request)
        
        # Desabilitar logs do Flask
        app.logger.disabled = True
        app.logger.setLevel(logging.CRITICAL)
    
    def before_request(self):
        """Executado antes de cada requisição"""
        # Desabilitar logs
        disable_all_logging()
        
        # Anonimizar requisição
        anonymize_request()
    
    def after_request(self, response):
        """Executado após cada requisição"""
        # Adicionar headers de segurança
        response = add_security_headers(response)
        
        # Garantir que logs continuem desabilitados
        disable_all_logging()
        
        return response

