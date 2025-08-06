import os
import base64
import json
import logging
from flask import Blueprint, request, jsonify
import requests
from src.middleware.security import no_logging_decorator, disable_all_logging

# Configurar logging para não salvar nada
disable_all_logging()

payment_bp = Blueprint("payment", __name__)

# Chaves do PagFlex (fornecidas pelo usuário)
PUBLIC_KEY = "pk_Lb36FpUkSiXw24roWxzJ6jofpb2MvV8A9y8ecIyPZWwRsCKC"
SECRET_KEY = "sk_8zwofVumfAPF1HlLoq3VoKrecvUlQ17JR8b2Nos9XdBUPtS-"

def create_auth_header():
    """Cria o header de autenticação Basic para PagFlex"""
    credentials = f"{PUBLIC_KEY}:{SECRET_KEY}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    return f"Basic {encoded_credentials}"

@payment_bp.route("/process-payment", methods=["POST", "OPTIONS"])
@no_logging_decorator
def process_payment():
    """
    Processa pagamento com cartão de crédito via PagFlex
    Totalmente anônimo - sem logs de IP, localização ou dados sensíveis
    """
    
    # Habilitar CORS para todas as origens
    if request.method == "OPTIONS":
        response = jsonify({"status": "ok"})
        response.headers.add("Access-Control-Allow-Origin", "*")
        response.headers.add("Access-Control-Allow-Headers", "Content-Type, Authorization")
        response.headers.add("Access-Control-Allow-Methods", "POST, OPTIONS")
        return response
    
    try:
        # Obter dados da requisição
        data = request.get_json()
        
        if not data:
            response = jsonify({
                "success": False,
                "error": "Dados não fornecidos"
            })
            response.headers.add("Access-Control-Allow-Origin", "*")
            return response, 400
        
        # Validar campos obrigatórios
        required_fields = ["amount", "token", "customer", "items"]
        for field in required_fields:
            if field not in data:
                response = jsonify({
                    "success": False,
                    "error": f"Campo obrigatório ausente: {field}"
                })
                response.headers.add("Access-Control-Allow-Origin", "*")
                return response, 400
        
        # Preparar payload para PagFlex
        payload = {
            "amount": data["amount"],
            "paymentMethod": "credit_card",
            "token": data["token"],
            "customer": data["customer"],
            "items": data["items"]
        }
        
        # Adicionar campos opcionais se fornecidos
        if "description" in data:
            payload["description"] = data["description"]
        if "orderId" in data:
            payload["orderId"] = data["orderId"]
        
        # Headers para requisição ao PagFlex
        headers = {
            "Authorization": create_auth_header(),
            "Content-Type": "application/json",
            "User-Agent": "PaymentAPI/1.0"
        }
        
        # Fazer requisição para PagFlex
        pagflex_url = "https://api.pagflexbr.com/v1/transactions"
        
        response_pagflex = requests.post(
            pagflex_url,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        # Processar resposta do PagFlex
        if response_pagflex.status_code == 200 or response_pagflex.status_code == 201:
            result_data = response_pagflex.json()
            
            # Resposta de sucesso (sem logs)
            response = jsonify({
                "success": True,
                "transaction_id": result_data.get("id"),
                "status": result_data.get("status"),
                "amount": result_data.get("amount"),
                "data": result_data
            })
            response.headers.add("Access-Control-Allow-Origin", "*")
            return response, 200
            
        else:
            # Erro na transação
            try:
                error_data = response_pagflex.json()
            except:
                error_data = {"message": "Erro desconhecido no gateway"}
            
            response = jsonify({
                "success": False,
                "error": "Falha no processamento do pagamento",
                "details": error_data
            })
            response.headers.add("Access-Control-Allow-Origin", "*")
            return response, 400
            
    except requests.exceptions.Timeout:
        response = jsonify({
            "success": False,
            "error": "Timeout na comunicação com o gateway"
        })
        response.headers.add("Access-Control-Allow-Origin", "*")
        return response, 504
        
    except requests.exceptions.RequestException as e:
        response = jsonify({
            "success": False,
            "error": "Erro de comunicação com o gateway"
        })
        response.headers.add("Access-Control-Allow-Origin", "*")
        return response, 502
        
    except Exception as e:
        # Não logar a exceção para manter anonimato
        response = jsonify({
            "success": False,
            "error": "Erro interno do servidor"
        })
        response.headers.add("Access-Control-Allow-Origin", "*")
        return response, 500

@payment_bp.route("/health", methods=["GET"])
@no_logging_decorator
def health_check():
    """Endpoint de saúde da API"""
    response = jsonify({
        "status": "healthy",
        "service": "payment-api"
    })
    response.headers.add("Access-Control-Allow-Origin", "*")
    return response, 200



