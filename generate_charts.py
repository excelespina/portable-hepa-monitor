"""
generate_charts.py - Generate sensor data charts from CSV files

Author: Excel Espina
Date: February 2020
Creates time-series charts for temperature, humidity, and pressure data.
Includes filter efficiency estimation.
"""
import matplotlib
matplotlib.use('Agg')  # headless mode for raspberry pi
import matplotlib.pyplot as plt
import csv
import os
from datetime import datetime

DATA_DIR = 'data'
CHART_DIR = 'static/charts'

# Filter efficiency estimation constants
CLEAN_FILTER_DP = 0.1  # kPa baseline differential pressure for clean filter

def read_csv_column(filepath, column):
    timestamps, vals = [], []
    try:
        with open(filepath, 'r') as f:
            for row in csv.DictReader(f):
                ts = row.get('timestamp', '')
                timestamps.append(datetime.strptime(ts, '%Y-%m-%d %H:%M:%S'))
                vals.append(float(row.get(column, 0)))
    except Exception as e:
        print('Error reading', column, ':', e)
    return timestamps, vals

def estimate_filter_efficiency(dp_values):
    # rough estimate - higher dp means more clogged
    if not dp_values:
        return []
    efficiency = []
    for dp in dp_values:
        if dp <= 0:
            efficiency.append(99.97)
        else:
            eff = max(0, 99.97 - (dp / CLEAN_FILTER_DP) * 10)
            efficiency.append(eff)
    return efficiency

def generate_chart(metric, data, filename):
    timestamps, values = data
    if not timestamps:
        return None
    # TODO: make charts look better
    fig, ax = plt.subplots(figsize=(10, 6))
    if metric == 'temperature':
        ax.plot(timestamps, values, color='tab:red')
        ax.set_ylabel('Temperature (C)')
    elif metric == 'humidity':
        ax.plot(timestamps, values, color='tab:blue')
        ax.set_ylabel('Humidity (%)')
    elif metric == 'differential_pressure':
        ax.plot(timestamps, values, color='green')
        ax.set_ylabel('Differential Pressure (kPa)')
    elif metric == 'filter_efficiency':
        ax.plot(timestamps, values, color='orange')
        ax.set_ylabel('Estimated Efficiency (%)')
    ax.set_xlabel('Time')
    ax.set_title('Sensor Data - ' + str(timestamps[0].date()))
    ax.grid(True)
    plt.xticks(rotation=45)
    filepath = os.path.join(CHART_DIR, filename + '.png')
    fig.tight_layout()
    fig.savefig(filepath)
    plt.close(fig)
    return filepath

def generate_all_charts():
    os.makedirs(CHART_DIR, exist_ok=True)
    csv_files = sorted([f for f in os.listdir(DATA_DIR) if f.endswith('.csv')], reverse=True)
    if not csv_files:
        print('No CSV files found in', DATA_DIR)
        return []
    latest = os.path.join(DATA_DIR, csv_files[0])
    print('Using data from:', latest)
    charts = []
    ts, temp = read_csv_column(latest, 'temp')
    ts2, hum = read_csv_column(latest, 'humidity')
    ts3, pres = read_csv_column(latest, 'diff_pressure')
    for m, d, n in [('temperature', (ts, temp), 'temperature'), ('humidity', (ts2, hum), 'humidity'), ('differential_pressure', (ts3, pres), 'pressure')]:
        p = generate_chart(m, d, n)
        if p:
            charts.append(p)
    # filter efficiency
    eff = estimate_filter_efficiency(pres)
    if ts3 and eff:
        p = generate_chart('filter_efficiency', (ts3, eff), 'efficiency')
        if p:
            charts.append(p)
    # combined overview chart
    if ts:
        fig, ax = plt.subplots(figsize=(12, 8))
        if temp: ax.plot(ts, temp, color='tab:red', label='Temperature')
        if hum: ax.plot(ts2, hum, color='tab:blue', label='Humidity')
        if pres: ax.plot(ts3, pres, color='tab:green', label='Pressure')
        ax.set_xlabel('Time')
        ax.set_title('Sensor Overview - ' + str(ts[0].date()))
        ax.legend()
        ax.grid(True)
        plt.xticks(rotation=45)
        fig.tight_layout()
        fig.savefig(os.path.join(CHART_DIR, 'overview.png'))
        plt.close(fig)
        charts.append(os.path.join(CHART_DIR, 'overview.png'))
    return charts

if __name__ == '__main__':
    generated = generate_all_charts()
    print('Generated', len(generated), 'charts')
