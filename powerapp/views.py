# imports 
import matplotlib
matplotlib.use('Agg')  # Anti-Grain Geometry backend for graphs
import matplotlib.pyplot as plt
import pandas as pd
import os
from django.conf import settings
from django.shortcuts import render

def dashboard(request):
    df_renew = pd.read_csv('powerapp/data/renewablesTotalPowerGeneration.csv')
    df_nonrenew = pd.read_csv('powerapp/data/nonRenewablesTotalPowerGeneration.csv')

    # Summaries
    renew_total = df_renew['Contribution (TWh)'].sum()
    nonrenew_total = df_nonrenew['Contribution (TWh)'].sum()

    # Save first chart
    charts_dir = os.path.join(settings.BASE_DIR, 'powerapp', 'static', 'charts')
    os.makedirs(charts_dir, exist_ok=True)

    plt.figure(figsize=(6,6))
    plt.pie([renew_total, nonrenew_total],
            labels=['Renewable','Non-Renewable'],
            autopct='%1.1f%%')
    plt.title('Energy | Renewable vs. Non-renewable')
    plt.savefig(os.path.join(charts_dir, 'global_generation.png'))
    plt.close()

    # Second chart: renewable breakdown
    df_renew_filtered = df_renew[df_renew['Mode of Generation'] != 'Total']

    fig, ax = plt.subplots(figsize=(9, 9))  # Increased sizing - otherwise labels clustered
    wedges, texts, autotexts = ax.pie(
        df_renew_filtered['Contribution (TWh)'],
        labels=None,  # Removes cramped labels?
        autopct='%1.1f%%',
        startangle=140,
        wedgeprops=dict(width=0.4)
    )

    # add legend outside chart
    ax.legend(
        wedges,
        df_renew_filtered['Mode of Generation'],
        title="Sources",
        loc="center left",
        bbox_to_anchor=(1, 0, 0.5, 1)
    )

    ax.set_title('Modes of Renewable Generation')
    plt.tight_layout()

    plt.savefig(os.path.join(charts_dir, 'renewable_breakdown.png'), bbox_inches='tight')
    plt.close()

    # Line Chart: Renewable generation Trends Over Time
    df_trends = pd.read_csv('powerapp/data/renewablePowerGeneration97-17.csv')

    plt.figure(figsize=(10, 6))
    plt.plot(df_trends['Year'], df_trends['Hydro(TWh)'], label='Hydro')
    plt.plot(df_trends['Year'], df_trends['Biofuel(TWh)'], label='Biofuel')
    plt.plot(df_trends['Year'], df_trends['Solar PV (TWh)'], label='Solar')
    plt.plot(df_trends['Year'], df_trends['Geothermal (TWh)'], label='Geothermal')

    plt.title('Renewable Power Generation Trends (1997–2017)')
    plt.xlabel('Year')
    plt.ylabel('Contribution (TWh)')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(os.path.join(charts_dir, 'renewable_trends.png'))
    plt.close()


    return render(request, 'powerapp/dashboard.html')
