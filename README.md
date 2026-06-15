# 📊 Validador de Recibos DCTFWeb

Este script em Python foi desenvolvido para automatizar a auditoria e conferência em lote dos recibos de entrega da **DCTFWeb** (Declaração de Débitos e Créditos Tributários Federais Previdenciários e de Outras Entidades e Fundos). 

O programa cruza uma listagem de clientes ativa com os arquivos PDF salvos em uma pasta para garantir que nenhum protocolo de envio tenha ficado para trás no fechamento do mês.

## 🛠️ Como Funciona a Inteligência do Script

Os recibos da DCTFWeb possuem armadilhas de leitura comuns para scripts tradicionais. Este programa foi blindado para contornar esses cenários:
* [cite_start]**Foco no Período de Apuração:** O script ignora a data completa de transmissão gerada no rodapé pelo SERPRO (ex: `14/05/2026`) [cite: 113] [cite_start]e ancora a busca cirurgicamente no campo `Período de apuração` (ex: `04/2026`)[cite: 93]. Isso evita que o documento seja classificado no mês errado.
* [cite_start]**Leitura de CNPJ Nativa:** Extrai o CNPJ diretamente do cabeçalho estruturado do PDF[cite: 93], limpando pontos, barras e traços para garantir o cruzamento correto de dados, mesmo que o arquivo esteja nomeado fora do padrão da empresa.

---

## 🚀 Como Instalar e Rodar

### 1. Pré-requisitos
Certifique-se de ter o **Python 3.x** e a biblioteca `pypdf` instalada no sistema operacional:

```bash
pip install pypdf