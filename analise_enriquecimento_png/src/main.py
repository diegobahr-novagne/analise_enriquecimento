# src/main.py

import os
from data_loader import load_data
from analyzer import analyze_data
from visualizer import generate_report

def main():
    """
    Função principal que orquestra a análise para todos os fornecedores.
    """
    base_data_folder = os.path.join(os.path.dirname(__file__), '..', 'data')
    output_folder = os.path.join(os.path.dirname(__file__), '..', 'reports')
    
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    providers = [d for d in os.listdir(base_data_folder) if os.path.isdir(os.path.join(base_data_folder, d))]

    for provider in providers:
        print(f"Analisando dados do fornecedor: {provider.upper()}")
        provider_folder = os.path.join(base_data_folder, provider)
        
        df_envio, df_retorno, retorno_filename = load_data(provider_folder)

        if df_envio is None or df_retorno is None:
            print(f"Não foi possível carregar os dados para o fornecedor: {provider.upper()}. Pulando...")
            print("-" * 30)
            continue
            
        analysis_results = analyze_data(df_retorno)
        analysis_results['total_cpfs_enviados'] = len(df_envio)
        
        # --- NOVA LÓGICA PARA ADICIONAR "SEM RETORNO" ---
        sem_retorno = len(df_envio) - analysis_results['total_cpfs_retornados']
        analysis_results['priority_counts']['Sem Retorno'] = sem_retorno
        
        generate_report(analysis_results, provider, retorno_filename, output_folder)
        print("-" * 30)

if __name__ == '__main__':
    main()