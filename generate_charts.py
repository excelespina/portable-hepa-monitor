"""
generate_charts.py - Generate sensor data charts from CSV files

Author: Excel Espina
Date: January 2020
Creates time-series charts for temperature data.
"""
import matplotlib
import matplotlib.pyplot as plt
import csv
import os
from datetime import datetime

DATA_DIR = 'data'
CHART_DIR = 'static/charts'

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

def generate_chart(metric, data, filename):
    timestamps, values = data
    if not timestamps:
        return None
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(timestamps, values, color='tab:red')
    ax.set_ylabel('Temperature (C)')
    ax.set_xlabel('Time')
    ax.set_title('Temperature - ' + str(timestamps[0].date()))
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
    p = generate_chart('temperature', (ts, temp), 'temperature')
    if p:
        charts.append(p)
    return charts

if __name__ == '__main__':
    generated = generate_all_charts()
    print('Generated', len(generated), 'charts')
