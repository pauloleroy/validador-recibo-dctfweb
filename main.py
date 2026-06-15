import os
import re
import csv
from pypdf import PdfReader

def limpar_cnpj(cnpj_str):
    """Remove caracteres não numéricos do CNPJ para padronizar a busca."""
    return re.sub(r'\D', '', str(cnpj_str))

def extrair_dados_dctfweb(caminho_pdf):
    """Extrai o texto do PDF da DCTFWeb e identifica o CNPJ e o Período de Apuração (MM/AAAA)."""
    try:
        reader = PdfReader(caminho_pdf)
        texto_completo = ""
        for page in reader.pages:
            texto_completo += page.extract_text() or ""
        
        # Unifica o texto tirando quebras de linha e espaços extras
        texto_unificado = " ".join(texto_completo.split())
        
        # 1. CAPTURA DO CNPJ
        cnpj = None
        cnpj_match = re.search(r'\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}', texto_unificado)
        if cnpj_match:
            cnpj = limpar_cnpj(cnpj_match.group(0))
            
        # 2. CAPTURA DO PERÍODO DE APURAÇÃO (PA)
        pa = None
        # Na DCTFWeb, o período vem logo após a expressão "Período de apuração"
        pa_match = re.search(r'Período\s+de\s+apuração\s+([0-1]\d/\d{4})', texto_unificado, re.IGNORECASE)
        
        if pa_match:
            pa = pa_match.group(1)
        else:
            # Fallback caso a ordem do texto mude por alguma razão: busca qualquer MM/AAAA isolado
            # (evitando a data de transmissão que vem completa como DD/MM/AAAA)
            todas_datas = re.findall(r'\b([0-1]\d/\d{4})\b', texto_unificado)
            if todas_datas:
                pa = todas_datas[0] # Geralmente a primeira data isolada é a competência
                
        return cnpj, pa
    except Exception as e:
        return None, None

def mapear_pasta_dctfweb(caminho_pasta, mes_ano_alvo):
    """Varre a pasta e cria um dicionário indexado pelo CNPJ com as DCTFWebs encontradas."""
    pdfs_encontrados = {}
    
    if not os.path.exists(caminho_pasta):
        print(f"❌ Erro: A pasta '{caminho_pasta}' não foi encontrada.")
        return pdfs_encontrados

    print("🔍 Escaneando a pasta de PDFs da DCTFWeb... Aguarde.")
    for arquivo in os.listdir(caminho_pasta):
        if arquivo.lower().endswith('.pdf'):
            caminho_completo = os.path.join(caminho_pasta, arquivo)
            cnpj, pa = extrair_dados_dctfweb(caminho_completo)
            
            # Valida se o documento pertence ao mês/ano alvo informado no prompt
            if cnpj and pa == mes_ano_alvo:
                pdfs_encontrados[cnpj] = arquivo
                
    return pdfs_encontrados

def executar_validacao():
    print("--- VALIDADOR DE RECIBOS DCTFWEB ---")
    
    # Inputs do usuário via prompt
    caminho_lista = r'C:\Users\paulo\dev\verificador-recibo-dctfweb\empresas.csv'
    caminho_pasta = input("Digite o caminho da pasta onde estão os PDFs da DCTFWeb: ").strip()
    mes_ano_alvo = input("Digite o mês e ano de apuração (formato MM/AAAA, ex: 04/2026): ").strip()
    
    if not os.path.exists(caminho_lista):
        print("❌ Arquivo de lista CSV não encontrado!")
        return

    # Mapeia todas as DCTFWebs válidas da pasta
    pdfs_disponiveis = mapear_pasta_dctfweb(caminho_pasta, mes_ano_alvo)
    
    relatorio_final = []
    
    # Lendo a mesma lista de empresas informada anteriormente
    with open(caminho_lista, mode='r', encoding='utf-8-sig') as csv_file:
        reader = csv.DictReader(csv_file, delimiter=';')
        
        if 'cnpj' not in [col.lower() for col in reader.fieldnames]:
            print("❌ Erro: O arquivo CSV deve conter uma coluna chamada 'cnpj'.")
            return
            
        print("\n📊 --- PROCESSANDO E CONFERINDO DCTFWEB ---")
        for linha in reader:
            cnpj_raw = linha.get('cnpj') or linha.get('CNPJ')
            nome_empresa = linha.get('nome') or linha.get('NOME') or "Empresa Não Identificada"
            
            if not cnpj_raw:
                continue
                
            cnpj_alvo = limpar_cnpj(cnpj_raw)
            
            # Cruzamento de dados de forma idêntica ao primeiro programa
            if cnpj_alvo in pdfs_disponiveis:
                status = "✔ ENCONTRADO"
                arquivo_correspondente = pdfs_disponiveis[cnpj_alvo]
            else:
                status = "❌ FALTANDO"
                arquivo_correspondente = "-"
                
            print(f"[{status}] CNPJ: {cnpj_raw} | {nome_empresa} -> {arquivo_correspondente}")
            
            relatorio_final.append({
                'CNPJ': cnpj_raw,
                'Nome': nome_empresa,
                'Status': status,
                'Arquivo': arquivo_correspondente
            })

    # Exporta o resultado em uma nova planilha de conferência focada em DCTFWeb
    arquivo_saida = f"Resultado_Conferencia_DCTFWeb_{mes_ano_alvo.replace('/', '_')}.csv"
    with open(arquivo_saida, mode='w', encoding='utf-8-sig', newline='') as f_out:
        writer = csv.DictWriter(f_out, fieldnames=['CNPJ', 'Nome', 'Status', 'Arquivo'], delimiter=';')
        writer.writeheader()
        writer.writerows(relatorio_final)
        
    print(f"\n✨ Conferência DCTFWeb concluída! Resultado salvo em: {arquivo_saida}")

if __name__ == "__main__":
    executar_validacao()