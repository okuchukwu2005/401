from flask import Flask, render_template, request, jsonify
import pandas as pd
import os

app = Flask(__name__)

DATA_FILE = "data/data.csv"
DEVIATION_THRESHOLD = 30  # percent

# Load data once (you can add reload logic later if needed)
df = pd.read_csv(DATA_FILE)

@app.route('/')
def index():
    years = sorted(df['Year'].unique().astype(str).tolist())
    months = sorted(df['Month'].unique().tolist())
    
    selected_year = request.args.get('year', years[0] if years else '2025')
    selected_month = request.args.get('month', months[0] if months else 'January')
    
    # Filter data for chart & summary
    filtered = df[(df['Year'] == int(selected_year)) & (df['Month'] == selected_month)].copy()
    
    # Prepare data for Chart.js
    sectors = filtered['Sector'].tolist()
    allocated = filtered['Allocated'].tolist()
    spent = filtered['Spent'].tolist()
    
    deviation = []
    colors = []
    for a, s in zip(allocated, spent):
        dev = ((a - s) / a * 100) if a != 0 else 0
        deviation.append(round(dev, 1))
        colors.append('rgba(220, 53, 69, 0.7)' if dev > DEVIATION_THRESHOLD else 'rgba(40, 167, 69, 0.7)')
    
    total_allocated = sum(allocated)
    total_spent = sum(spent)
    
    # Suspicious / normal for summary
    filtered['Deviation (%)'] = deviation
    suspicious = filtered[filtered['Deviation (%)'] > DEVIATION_THRESHOLD]['Sector'].tolist()
    normal = filtered[filtered['Deviation (%)'] <= DEVIATION_THRESHOLD]['Sector'].tolist()
    
    return render_template(
        'index.html',
        years=years,
        months=months,
        selected_year=selected_year,
        selected_month=selected_month,
        sectors=sectors,
        allocated=allocated,
        spent=spent,
        deviation=deviation,
        deviation_colors=colors,
        total_allocated=total_allocated,
        total_spent=total_spent,
        suspicious=suspicious,
        normal=normal,
        threshold=DEVIATION_THRESHOLD
    )

if __name__ == '__main__':
    os.makedirs("data", exist_ok=True)
    os.makedirs("templates", exist_ok=True)
    os.makedirs("static/css", exist_ok=True)
    app.run(debug=True)