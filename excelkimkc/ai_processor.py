import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import re
import json

def read_file(file_path):
    """Safely read Excel or CSV"""
    if file_path.endswith(('.xlsx', '.xls')):
        return pd.read_excel(file_path)
    else:
        return pd.read_csv(file_path)

def detect_data_type(file_path):
    """AI detects what type of data it is"""
    df = read_file(file_path)

    # Keywords detection
    text = ' '.join(df.columns.astype(str).str.lower())
    text += ' ' + ' '.join(df.columns[:5].astype(str).str.lower())

    scores = {
        'sales': len(re.findall(r'sale|revenue|profit|expense|income|cost|price', text)),
        'attendance': len(re.findall(r'attend|present|absent|name|roll|student|class', text)),
        'results': len(re.findall(r'mark|score|grade|result|percentage|rank|subject', text)),
        'finance': len(re.findall(r'balance|account|bank|transaction|gst|tax', text)),
        'general': 1
    }

    data_type = max(scores, key=scores.get)
    confidence = min(scores[data_type] / 5 * 100, 95)

    return data_type, confidence / 100


def process_excel_ai(file_path, auto_charts=True, auto_summary=True):
    """Main AI Processing Engine"""
    df = read_file(file_path)

    # AI Data Cleaning
    df_clean = clean_data_ai(df)

    charts = []
    if auto_charts:
        charts = generate_ai_charts(df_clean)

    insights = []
    if auto_summary:
        insights = generate_ai_insights(df_clean)

    return {
        'df': df_clean,
        'charts': charts,
        'insights': insights,
        'summary': {
            'rows': len(df_clean),
            'columns': len(df_clean.columns),
            'missing': df_clean.isnull().sum().sum()
        }
    }


def clean_data_ai(df):
    """AI Smart Data Cleaning"""
    df_clean = df.copy()

    # Remove unnamed / blank columns safely
    df_clean = df_clean.loc[:, ~df_clean.columns.astype(str).str.contains("^Unnamed")]

    # Fill missing values
    for col in df_clean.columns:
        if df_clean[col].dtype == 'object':
            df_clean[col].fillna('Unknown', inplace=True)
        else:
            df_clean[col].fillna(df_clean[col].median(), inplace=True)

    # Remove duplicates
    df_clean.drop_duplicates(inplace=True)

    # Auto numeric conversion
    for col in df_clean.columns:
        if df_clean[col].dtype == 'object':
            temp = pd.to_numeric(df_clean[col], errors='ignore')
            if str(temp.dtype) != 'object':
                df_clean[col] = temp

    return df_clean.reset_index(drop=True)


def generate_ai_charts(df):
    """AI Auto Chart Generation"""
    charts = []

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=['object']).columns.tolist()

    if len(numeric_cols) >= 1:
        top_col = numeric_cols[0]

        # Bar Chart
        if len(cat_cols) > 0:
            cat_col = cat_cols[0]
            try:
                top_data = df.nlargest(10, top_col)[[cat_col, top_col]]
                fig = px.bar(top_data, x=cat_col, y=top_col,
                             title=f"Top 10 {top_col} by {cat_col}")
                charts.append(fig)
            except:
                pass

        # Distribution
        try:
            fig2 = px.histogram(df, x=top_col, title=f"{top_col} Distribution")
            charts.append(fig2)
        except:
            pass

    # Correlation Heatmap
    if len(numeric_cols) >= 2:
        try:
            corr_df = df[numeric_cols].corr()
            fig3 = px.imshow(corr_df, text_auto=True, aspect="auto",
                             title="Column Correlations")
            charts.append(fig3)
        except:
            pass

    return charts


def generate_ai_insights(df):
    """AI Generated Insights"""
    insights = []
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    total_rows = len(df)

    for col in numeric_cols:
        mean_val = df[col].mean()
        max_val = df[col].max()
        min_val = df[col].min()

        insights.append(f"📊 {col}: Average = {mean_val:.1f}, Range = {min_val:.1f} - {max_val:.1f}")

        # Outliers
        q1, q3 = df[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        outliers = ((df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)).sum()

        if outliers > 0:
            insights.append(f"⚠️ {col}: {outliers} potential outliers detected")

    insights.append(f"✅ Dataset cleaned: {total_rows} rows, {len(df.columns)} columns")
    insights.append(f"🔍 {df.isnull().sum().sum()} missing values fixed")

    return insights[:8]"🔍 {df.isnull().sum().sum()} missing values fixed")
    
    return insights[:8]  # Limit to 8 insights
