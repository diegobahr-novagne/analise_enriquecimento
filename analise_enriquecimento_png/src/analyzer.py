# src/analyzer.py

import pandas as pd
import numpy as np

def classify_phone(phone):
    """
    Classifica um número de telefone como 'CELULAR' ou 'FIXO' com base no padrão brasileiro,
    incluindo regras para números de 8 dígitos.
    """
    if pd.isna(phone):
        return None
    
    phone_str = str(phone).replace('.0', '') # Remove '.0' caso o número seja lido como float
    
    # REGRA 1: Celulares modernos com 9 dígitos (maior prioridade)
    if len(phone_str) == 9 and phone_str.startswith('9'):
        return 'CELULAR'
    
    # REGRA 2: Verificações para números com 8 dígitos
    if len(phone_str) == 8:
        # REGRA 2a: Telefones fixos padrão
        if phone_str.startswith(('2', '3', '4', '5')):
            return 'FIXO'
        # REGRA 2b: Celulares antigos ou especiais (baseado em nova informação)
        if phone_str.startswith(('6', '7', '8', '9')):
            return 'CELULAR'
            
    # Se não se encaixar em nenhuma regra acima, é indeterminado
    return 'INDETERMINADO'

def analyze_data(df_retorno):
    df_retorno.columns = [col.upper() for col in df_retorno.columns]

    if 'NR_TEL' in df_retorno.columns and 'FONE1' not in df_retorno.columns:
        print("INFO: Layout do AFINDER detectado. Adaptando colunas...")
        rename_map = {}
        if 'ENDERECO' in df_retorno.columns:
            rename_map['ENDERECO'] = 'ENDERECO_COMPLETO'
        fone_cols_raw = sorted([col for col in df_retorno.columns if col.startswith('NR_TEL')])
        for i, col_name in enumerate(fone_cols_raw[:7]):
            rename_map[col_name] = f'FONE{i+1}'
        email_cols_raw = sorted([col for col in df_retorno.columns if col.startswith('EMAIL')])
        for i, col_name in enumerate(email_cols_raw[:3]):
            rename_map[col_name] = f'EMAIL{i+1}'
        df_retorno.rename(columns=rename_map, inplace=True)
        print("INFO: Colunas adaptadas com sucesso.")

    phone_cols = [f'FONE{i}' for i in range(1, 8) if f'FONE{i}' in df_retorno.columns]
    
    phone_classifications = df_retorno[phone_cols].map(classify_phone)
    
    total_phones = df_retorno[phone_cols].notna().sum().sum()
    mobile_phones = (phone_classifications == 'CELULAR').sum().sum()
    landline_phones = (phone_classifications == 'FIXO').sum().sum()
    indeterminate_phones = (phone_classifications == 'INDETERMINADO').sum().sum()

    total_emails = 0
    for i in range(1, 4):
        email_col = f'EMAIL{i}'
        if email_col in df_retorno.columns:
            total_emails += df_retorno[email_col].notna().sum()

    tem_telefone = ((phone_classifications == 'CELULAR') | (phone_classifications == 'FIXO')).any(axis=1)
    tem_email = pd.Series(False, index=df_retorno.index)
    for i in range(1, 4):
        email_col = f'EMAIL{i}'
        if email_col in df_retorno.columns:
            tem_email = tem_email | df_retorno[email_col].notna()
    tem_endereco = df_retorno['ENDERECO_COMPLETO'].notna() if 'ENDERECO_COMPLETO' in df_retorno.columns else pd.Series(False, index=df_retorno.index)
    
    mask_completo = tem_telefone & tem_email & tem_endereco
    mask_com_telefone = tem_telefone & ~mask_completo
    mask_somente_email = tem_email & ~tem_telefone & ~tem_endereco
    mask_somente_endereco = tem_endereco & ~tem_telefone & ~tem_email
    
    count_completo = mask_completo.sum()
    count_com_telefone = mask_com_telefone.sum()
    count_somente_email = mask_somente_email.sum()
    count_somente_endereco = mask_somente_endereco.sum()
    
    count_outros_retornos = len(df_retorno) - (count_completo + count_com_telefone + count_somente_email + count_somente_endereco)

    priority_counts = {
        'Enriquecido Completo': count_completo,
        'Retorno com Telefone': count_com_telefone,
        'Somente E-mail': count_somente_email,
        'Somente Endereço': count_somente_endereco,
        'Outros Retornos': count_outros_retornos
    }

    return {
        'total_phones': int(total_phones),
        'mobile_phones': int(mobile_phones),
        'landline_phones': int(landline_phones),
        'indeterminate_phones': int(indeterminate_phones),
        'total_emails': int(total_emails),
        'priority_counts': {k: int(v) for k, v in priority_counts.items()},
        'total_cpfs_retornados': len(df_retorno)
    }