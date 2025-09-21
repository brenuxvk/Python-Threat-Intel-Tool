# -*- coding: utf-8 -*-
import requests
import sys
import json

def load_api_key():
    """Carrega a chave de API do arquivo config.json."""
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
            return config.get('abuseipdb_api_key')
    except FileNotFoundError:
        return None
    except json.JSONDecodeError:
        return None

def check_ip_reputation(api_key, ip_address):
    """Consulta a API do AbuseIPDB para verificar a reputação de um IP."""
    
    # Endpoint da API
    url = 'https://api.abuseipdb.com/api/v2/check'

    # Parâmetros da requisição
    params = {
        'ipAddress': ip_address,
        'maxAgeInDays': '90' # Verificar denúncias nos últimos 90 dias
    }

    # Headers da requisição, incluindo a chave de API
    headers = {
        'Accept': 'application/json',
        'Key': api_key
    }

    print(f"[*] Consultando reputação do IP: {ip_address}...")
    
    try:
        response = requests.get(url=url, headers=headers, params=params)
        response.raise_for_status() # Lança um erro para respostas HTTP ruins (4xx ou 5xx)
        
        # Decodifica a resposta JSON
        data = response.json()
        
        # Exibe o relatório
        print_report(data['data'])

    except requests.exceptions.RequestException as e:
        print(f"[ERRO] Falha na requisição: {e}")
    except KeyError:
        print("[ERRO] Resposta inesperada da API. Verifique os dados recebidos.")


def print_report(data):
    """Formata e exibe os dados recebidos da API."""
    print("\n--- Relatório de Reputação (AbuseIPDB) ---")
    
    if data.get('abuseConfidenceScore') is None:
        print(f"O IP {data.get('ipAddress')} não foi encontrado na base de dados.")
        return

    score = data['abuseConfidenceScore']
    country = data.get('countryCode', 'N/A')
    domain = data.get('domain', 'N/A')
    total_reports = data.get('totalReports', 0)
    
    print(f"Endereço IP:         {data['ipAddress']}")
    print(f"Pontuação de Abuso:  {score}%")
    print(f"País:                {country}")
    print(f"Domínio:             {domain}")
    print(f"Total de Denúncias:  {total_reports}")

    if score > 0:
        print("\n[!] Este IP é considerado malicioso!")
    else:
        print("\n[OK] Este IP não tem reputação negativa conhecida.")
        
    print("\n--- Fim do Relatório ---")


def main():
    """Função principal do script."""
    api_key = load_api_key()
    if not api_key:
        print("[ERRO] Chave de API não encontrada ou arquivo 'config.json' inválido.")
        print("Certifique-se de que o arquivo 'config.json' existe e contém sua chave.")
        sys.exit(1)

    if len(sys.argv) != 2:
        print("Uso inválido!")
        print("Sintaxe: python ip_checker.py <endereço_de_ip>")
        print("Exemplo: python ip_checker.py 118.25.6.39")
        sys.exit(1)
        
    ip_to_check = sys.argv[1]
    check_ip_reputation(api_key, ip_to_check)

if __name__ == "__main__":
    main()