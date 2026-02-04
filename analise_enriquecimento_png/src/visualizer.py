# src/visualizer.py

import matplotlib.pyplot as plt
import seaborn as sns
import os
from datetime import datetime
from matplotlib.gridspec import GridSpec
import warnings 

def generate_report(analysis_results, provider_name, return_filename, output_folder='.'):
    """
    Gera um relatório visual com estilo gerencial (MODO ESCURO) e paleta de cores aprimorada.
    """
    plt.style.use('dark_background')
    plt.rcParams['font.family'] = 'sans-serif'
    plt.rcParams['font.sans-serif'] = 'Arial'
    
    # --- NOVA PALETA DE CORES GERENCIAL ---
    fig_bgcolor = '#1E1E1E'      
    ax_bgcolor = '#252525'       
    text_color = '#FFFFFF'       
    secondary_text_color = '#C0C0C0'
    
    # Cores para KPIs e Gráficos
    color_blue = '#42A5F5'
    color_green = '#66BB6A'
    color_gold_highlight = '#FFCA28' # Amarelo/Dourado para destaque
    color_grey = '#BDBDBD'
    color_orange = '#FFA726'
    color_purple = '#AB47BC'
    
    # Paleta específica para o gráfico de barras
    bar_palette = [color_blue, color_green, color_orange, color_purple, color_grey, '#78909C'] # Adicionado um cinza-azulado
    
    # --- Cálculo de KPIs ---
    cpfs_enviados = analysis_results['total_cpfs_enviados']
    cpfs_retornados = analysis_results['total_cpfs_retornados']
    taxa_retorno = (cpfs_retornados / cpfs_enviados * 100) if cpfs_enviados > 0 else 0
    total_telefones = analysis_results['total_phones']
    
    fig = plt.figure(figsize=(20, 12), dpi=120, facecolor=fig_bgcolor)
    gs_main = GridSpec(2, 1, figure=fig, height_ratios=[0.8, 4], hspace=0.4)

    fig.suptitle(f'Dashboard de Análise de Enriquecimento', fontsize=26, fontweight='bold', ha='center', color=text_color)
    plt.figtext(0.5, 0.925, f'Fornecedor: {provider_name.upper()} | Arquivo: {return_filename}', 
                fontsize=18, ha='center', color=secondary_text_color)

    # --- KPIs (com cores variadas) ---
    kpi_ax = fig.add_subplot(gs_main[0])
    kpi_ax.set_facecolor(fig_bgcolor)
    kpi_ax.axis('off')
    kpi_ax.text(0.15, 0.5, f'{cpfs_enviados}', fontsize=36, fontweight='bold', color=color_blue, ha='center')
    kpi_ax.text(0.15, 0.2, 'CPFs Enviados', fontsize=16, color=secondary_text_color, ha='center')
    kpi_ax.text(0.38, 0.5, f'{cpfs_retornados}', fontsize=36, fontweight='bold', color=color_green, ha='center')
    kpi_ax.text(0.38, 0.2, 'CPFs Retornados', fontsize=16, color=secondary_text_color, ha='center')
    kpi_ax.text(0.61, 0.5, f'{taxa_retorno:.1f}%', fontsize=36, fontweight='bold', color=color_gold_highlight, ha='center')
    kpi_ax.text(0.61, 0.2, 'Taxa de Retorno', fontsize=16, color=secondary_text_color, ha='center')
    kpi_ax.text(0.84, 0.5, f'{total_telefones}', fontsize=36, fontweight='bold', color=color_grey, ha='center')
    kpi_ax.text(0.84, 0.2, 'Total de Telefones', fontsize=16, color=secondary_text_color, ha='center')

    gs_charts = gs_main[1].subgridspec(1, 2, width_ratios=[1.5, 2], wspace=0.3)
    gs_left = gs_charts[0, 0].subgridspec(2, 1, height_ratios=[3, 1], hspace=0.05)
    
    ax1 = fig.add_subplot(gs_left[0, 0]) 
    ax_legend = fig.add_subplot(gs_left[1, 0]) 
    ax_legend.axis('off')

    ax1.set_facecolor(ax_bgcolor)
    ax1.set_title('Retorno Telefone Móvel x Fixo', fontsize=20, fontweight='bold', pad=20, color=text_color)
    
    phone_counts = [analysis_results['mobile_phones'], analysis_results['landline_phones']]
    
    if sum(phone_counts) > 0:
        labels = ['Móveis', 'Fixos']
        total_phones_chart = sum(phone_counts)
        legend_labels = [f"{label}: {count} ({count/total_phones_chart:.1%})" for label, count in zip(labels, phone_counts)]
        wedges, texts = ax1.pie(phone_counts, startangle=90, 
                                colors=[color_green, color_grey], # Cores específicas para este gráfico
                                wedgeprops=dict(width=0.4, edgecolor=ax_bgcolor))
        ax1.text(0, 0, f'Total\n{total_phones_chart}\nTelefones', ha='center', va='center', fontsize=16, fontweight='bold', color=text_color)
        ax_legend.legend(wedges, legend_labels, loc="upper center", fontsize=16, frameon=False, ncol=len(labels)) 
    else:
        ax1.text(0.5, 0.5, 'Sem dados de telefone', ha='center', va='center', fontsize=16, color=secondary_text_color)

    # --- Gráfico de Barras (com barras coloridas) ---
    ax2 = fig.add_subplot(gs_charts[0, 1])
    ax2.set_facecolor(ax_bgcolor)
    ax2.set_title('CPFs por Categoria de Retorno', fontsize=20, fontweight='bold', pad=20, color=text_color)
    priority_counts = analysis_results['priority_counts']
    priority_labels = list(priority_counts.keys())
    priority_values = list(priority_counts.values())
    
    bars = ax2.barh(priority_labels, priority_values, color=bar_palette) # Usando a paleta de cores
    ax2.invert_yaxis()
    ax2.set_xlabel('Quantidade de CPFs', fontsize=14, color=secondary_text_color)
    ax2.tick_params(axis='both', colors=secondary_text_color, labelsize=14)
    ax2.grid(axis='x', linestyle='--', alpha=0.2)
    
    offset = ax2.get_xlim()[1] * 0.01 
    for bar in bars:
        width = bar.get_width()
        ax2.text(width + offset, bar.get_y() + bar.get_height()/2, f'{width}', 
                 va='center', ha='left', fontsize=14, color=text_color, fontweight='bold')
    sns.despine(ax=ax2, left=True, bottom=True)

    plt.figtext(0.99, 0.01, f'Desenvolvido pelo Control Desk | {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 
                ha='right', fontsize=10, color=secondary_text_color)
    
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        fig.tight_layout(rect=[0, 0.03, 1, 0.90])
    
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        
    safe_filename = "".join([c if c.isalnum() else "_" for c in return_filename])
    output_path = os.path.join(output_folder, f'{provider_name}_{safe_filename}.png')
    plt.savefig(output_path, facecolor=fig_bgcolor, bbox_inches='tight')
    plt.close()
    
    print(f"Dashboard salvo em: {output_path}")