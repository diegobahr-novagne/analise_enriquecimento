# src/data_loader.py

import pandas as pd
import os

def find_data_file(directory, extensions):
    """
    Encontra um único arquivo em um diretório que corresponda a uma das extensões fornecidas.
    """
    try:
        files = [f for f in os.listdir(directory) if f.lower().endswith(extensions)]
        
        if len(files) == 1:
            return os.path.join(directory, files[0])
        elif len(files) > 1:
            print(f"AVISO: Mais de um arquivo de dados ({extensions}) encontrado em '{directory}'. Pulando este fornecedor.")
            return None
        else:
            print(f"AVISO: Nenhum arquivo de dados ({extensions}) encontrado em '{directory}'.")
            return None
    except FileNotFoundError:
        print(f"AVISO: O diretório não existe: '{directory}'.")
        return None


def load_data(provider_folder):
    """
    Carrega os arquivos de envio e retorno, tratando duplicados e diferentes codificações.
    """
    envio_dir = os.path.join(provider_folder, 'envio')
    retorno_dir = os.path.join(provider_folder, 'retorno')

    envio_path = find_data_file(envio_dir, extensions=('.csv',))
    retorno_path = find_data_file(retorno_dir, extensions=('.txt', '.csv'))

    if not envio_path or not retorno_path:
        return None, None, None

    try:
        try:
            df_envio = pd.read_csv(envio_path, sep='|', on_bad_lines='skip', low_memory=False)
        except UnicodeDecodeError:
            print(f"INFO: Falha ao ler '{os.path.basename(envio_path)}' com UTF-8. Tentando com Latin-1.")
            df_envio = pd.read_csv(envio_path, sep='|', on_bad_lines='skip', encoding='latin-1', low_memory=False)

        try:
            df_retorno = pd.read_csv(retorno_path, sep='|', on_bad_lines='skip', low_memory=False)
        except UnicodeDecodeError:
            print(f"INFO: Falha ao ler '{os.path.basename(retorno_path)}' com UTF-8. Tentando com Latin-1.")
            df_retorno = pd.read_csv(retorno_path, sep='|', on_bad_lines='skip', encoding='latin-1', low_memory=False)
        
        # --- NOVO BLOCO DE CÓDIGO: Tratamento de Duplicados ---
        # 1. Normaliza os nomes das colunas para maiúsculas
        df_retorno.columns = [col.upper() for col in df_retorno.columns]
        
        # 2. Identifica a coluna de CPF dinamicamente
        cpf_column_name = None
        possible_cpf_cols = ['CPF_CNPJ', 'PF_CNPJ', 'CPF']
        for col in possible_cpf_cols:
            if col in df_retorno.columns:
                cpf_column_name = col
                break
        
        # 3. Remove duplicados se a coluna de CPF foi encontrada
        if cpf_column_name:
            linhas_antes = len(df_retorno)
            # Remove duplicados com base na coluna de CPF, mantendo a primeira ocorrência
            df_retorno.drop_duplicates(subset=[cpf_column_name], keep='first', inplace=True)
            linhas_depois = len(df_retorno)
            removidos = linhas_antes - linhas_depois
            
            if removidos > 0:
                print(f"INFO: {removidos} CPF(s) duplicado(s) foram removidos do arquivo de retorno.")
        else:
            print("AVISO: Nenhuma coluna de CPF ('CPF_CNPJ', 'PF_CNPJ', 'CPF') encontrada no arquivo de retorno. Não foi possível verificar duplicados.")

        retorno_filename = os.path.basename(retorno_path)
        
        return df_envio, df_retorno, retorno_filename
    except Exception as e:
        print(f"Erro ao ler os arquivos de dados para o fornecedor em {provider_folder}: {e}")
        return None, None, None