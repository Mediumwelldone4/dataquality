import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io
import base64
from datetime import datetime
import json
from typing import Dict, List, Any, Optional
import tempfile
import os

# AI libraries (optional import)
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

# Page configuration
st.set_page_config(
    page_title="Data Quality Pro for Serbia with AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Clean and modern CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');

    /* 전체 앱 스타일링 */
    .stApp {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        font-family: 'Inter', sans-serif;
    }

    .main .block-container {
        padding: 0;
        max-width: none;
    }

    .main-content {
        max-width: 1200px;
        margin: 0 auto;
        padding: 0 2rem 2rem 2rem;
    }

    /* 컴팩트한 상단 헤더 */
    .top-header {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-bottom: 1px solid #e5e7eb;
        padding: 1rem 0;
        margin-bottom: 2rem;
        position: sticky;
        top: 0;
        z-index: 100;
    }

    .header-content {
        display: flex;
        align-items: center;
        justify-content: space-between;
        max-width: 1200px;
        margin: 0 auto;
        padding: 0 1rem;
    }

    .logo {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }

    .logo h1 {
        font-size: 1.5rem;
        font-weight: 700;
        margin: 0;
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .status-indicator {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.875rem;
        color: #6b7280;
    }

    /* 일관된 카드 스타일 */
    .card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        border: 1px solid #e5e7eb;
        transition: all 0.2s ease;
    }

    .card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
    }

    .card h2, .card h3 {
        color: #1f2937;
        margin-top: 0;
        margin-bottom: 1rem;
    }

    .card h2 {
        font-size: 1.5rem;
        font-weight: 600;
    }

    .card h3 {
        font-size: 1.25rem;
        font-weight: 600;
    }

    /* 모던 메트릭 그리드 */
    .metrics-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1.5rem;
        margin: 2rem 0;
    }

    .modern-metric {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        display: flex;
        align-items: center;
        gap: 1rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
        border: 1px solid #f1f5f9;
        transition: all 0.3s ease;
    }

    .modern-metric:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.12);
    }

    .metric-icon {
        width: 48px;
        height: 48px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        flex-shrink: 0;
    }

    .metric-icon.primary {
        background: rgba(99, 102, 241, 0.1);
        color: #6366f1;
    }

    .metric-icon.success {
        background: rgba(16, 185, 129, 0.1);
        color: #10b981;
    }

    .metric-icon.warning {
        background: rgba(245, 158, 11, 0.1);
        color: #f59e0b;
    }

    .metric-icon.error {
        background: rgba(239, 68, 68, 0.1);
        color: #ef4444;
    }

    .metric-content {
        flex: 1;
        min-width: 0;
    }

    .metric-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #1f2937;
        line-height: 1.2;
        margin-bottom: 0.25rem;
    }

    .metric-title {
        font-size: 0.875rem;
        color: #6b7280;
        font-weight: 500;
    }

    @media (max-width: 768px) {
        .metrics-grid {
            grid-template-columns: 1fr;
            gap: 1rem;
        }

        .modern-metric {
            padding: 1rem;
        }

        .metric-value {
            font-size: 1.5rem;
        }
    }

    /* 상태별 색상 */
    .primary { color: #6366f1; }
    .success { color: #10b981; }
    .warning { color: #f59e0b; }
    .error { color: #ef4444; }

    /* 상태 뱃지 */
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.5rem 1rem;
        border-radius: 50px;
        font-size: 0.9rem;
        font-weight: 600;
        margin: 0.5rem 0;
    }

    .badge-success {
        background: #ecfdf5;
        color: #059669;
        border: 1px solid #a7f3d0;
    }

    .badge-warning {
        background: #fef3c7;
        color: #d97706;
        border: 1px solid #fde68a;
    }

    .badge-error {
        background: #fee2e2;
        color: #dc2626;
        border: 1px solid #fecaca;
    }

    /* 아이콘 */
    .icon {
        margin-right: 0.5rem;
        font-size: 1.1rem;
    }

    .icon-large {
        font-size: 2.5rem;
        margin-bottom: 1rem;
        display: block;
    }

    /* 버튼 스타일 */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        transition: all 0.2s ease;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
    }

    /* 대형 업로드 히어로 섹션 */
    .upload-hero {
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border: 2px dashed #cbd5e1;
        border-radius: 24px;
        padding: 4rem 2rem;
        text-align: center;
        margin: 2rem 0;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }

    .upload-hero::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.05) 0%, rgba(139, 92, 246, 0.05) 100%);
        opacity: 0;
        transition: opacity 0.3s ease;
    }

    .upload-hero:hover {
        border-color: #6366f1;
        transform: translateY(-2px);
        box-shadow: 0 20px 40px rgba(99, 102, 241, 0.1);
    }

    .upload-hero:hover::before {
        opacity: 1;
    }

    .upload-content {
        position: relative;
        z-index: 1;
    }

    .upload-icon {
        font-size: 4rem;
        color: #6366f1;
        margin-bottom: 1.5rem;
        display: block;
        animation: float 3s ease-in-out infinite;
    }

    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }

    .upload-hero h2 {
        font-size: 1.75rem;
        font-weight: 600;
        color: #1f2937;
        margin: 0 0 0.75rem 0;
    }

    .upload-hero p {
        color: #6b7280;
        font-size: 1.1rem;
        margin: 0;
    }

    /* 파일 정보 인라인 표시 */
    .file-info {
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.2);
        border-radius: 16px;
        padding: 1rem 1.5rem;
        margin: 1rem 0;
        display: inline-block;
    }

    .file-details {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }

    /* 파일 업로더 스타일 개선 */
    .stFileUploader {
        margin: 2rem 0 !important;
    }

    .stFileUploader > div {
        border: 2px dashed #cbd5e1 !important;
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%) !important;
        padding: 4rem 2rem !important;
        border-radius: 24px !important;
        text-align: center !important;
        transition: all 0.3s ease !important;
    }

    .stFileUploader > div:hover {
        border-color: #6366f1 !important;
        transform: translateY(-2px);
        box-shadow: 0 20px 40px rgba(99, 102, 241, 0.1) !important;
    }

    .stFileUploader label {
        font-size: 1.75rem !important;
        font-weight: 600 !important;
        color: #1f2937 !important;
        text-align: center !important;
        display: block !important;
        margin-bottom: 0.75rem !important;
    }

    .stFileUploader small {
        color: #6b7280 !important;
        font-size: 1.1rem !important;
    }

    /* 데모 섹션 */
    .demo-section {
        text-align: center;
        padding: 2rem 0;
        border-top: 1px solid #e5e7eb;
        margin-top: 3rem;
    }

    .demo-content h3 {
        font-size: 1.25rem;
        font-weight: 600;
        color: #374151;
        margin: 0 0 0.5rem 0;
    }

    .demo-content p {
        color: #6b7280;
        font-size: 0.95rem;
        margin: 0 0 1.5rem 0;
    }

    /* 사이드바 개선 */
    .css-1d391kg {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-right: 1px solid #e5e7eb;
    }

    .sidebar-section {
        margin-bottom: 2rem;
    }

    .sidebar-section h3 {
        font-size: 1.1rem;
        font-weight: 600;
        color: #374151;
        margin: 0 0 1rem 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .sidebar-section h3 i {
        color: #6366f1;
        font-size: 1rem;
    }

    /* 시스템 상태 */
    .system-status {
        display: flex;
        flex-direction: column;
        gap: 0.5rem;
    }

    .status-item {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.875rem;
        padding: 0.25rem 0;
    }

    .status-item.available {
        color: #10b981;
    }

    .status-item.unavailable {
        color: #6b7280;
    }

    .status-item i {
        font-size: 0.5rem;
    }

    /* 점수 히어로 섹션 */
    .score-hero {
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-radius: 24px;
        padding: 3rem 2rem;
        margin: 2rem 0;
        border: 1px solid #e2e8f0;
    }

    .score-content {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 3rem;
        flex-wrap: wrap;
    }

    .score-circle {
        width: 160px;
        height: 160px;
        border: 8px solid;
        border-radius: 50%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        position: relative;
        background: white;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
    }

    .score-number {
        font-size: 3rem;
        font-weight: 800;
        line-height: 1;
    }

    .score-label {
        font-size: 1rem;
        color: #6b7280;
        font-weight: 600;
    }

    .score-info {
        text-align: left;
    }

    .score-info h2 {
        font-size: 2rem;
        font-weight: 700;
        color: #1f2937;
        margin: 0 0 1rem 0;
    }

    .score-status {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        font-size: 1.25rem;
        font-weight: 600;
    }

    .score-status i {
        font-size: 1.5rem;
    }

    @media (max-width: 768px) {
        .score-content {
            flex-direction: column;
            gap: 2rem;
            text-align: center;
        }

        .score-info {
            text-align: center;
        }
    }

    /* 데이터프레임 */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        border: 1px solid #e5e7eb;
    }

    /* 알림 */
    .stAlert {
        border-radius: 12px;
        border: 1px solid #e5e7eb;
    }

    /* 그리드 레이아웃 */
    .grid {
        display: grid;
        gap: 1rem;
        margin: 1rem 0;
    }

    .grid-2 { grid-template-columns: 1fr 1fr; }
    .grid-3 { grid-template-columns: repeat(3, 1fr); }
    .grid-4 { grid-template-columns: repeat(4, 1fr); }

    @media (max-width: 768px) {
        .grid-2, .grid-3, .grid-4 {
            grid-template-columns: 1fr;
        }
    }

    /* 여백 조정 */
    .mt-1 { margin-top: 0.5rem; }
    .mt-2 { margin-top: 1rem; }
    .mt-3 { margin-top: 1.5rem; }
    .mb-1 { margin-bottom: 0.5rem; }
    .mb-2 { margin-bottom: 1rem; }
    .mb-3 { margin-bottom: 1.5rem; }

    /* 섹션 간격 통일 */
    .section-spacing {
        margin: 2rem 0;
    }

    /* 컨테이너 정렬 */
    .content-container {
        max-width: 1200px;
        margin: 0 auto;
        padding: 0 1rem;
    }

    /* 반응형 열 간격 */
    .stColumns > div {
        gap: 1rem;
    }

    /* 메트릭 카드 통일 */
    .metric-card {
        min-height: 140px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
    }
</style>
""", unsafe_allow_html=True)

class DataQualityAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.analysis_results = {}

    def analyze_comprehensive(self) -> Dict[str, Any]:
        """Perform comprehensive data quality analysis"""
        results = {}

        try:
            results['basic_info'] = self._analyze_basic_info()
        except Exception as e:
            results['basic_info'] = {'error': f'Basic info analysis failed: {str(e)}'}

        try:
            results['missing_values'] = self._analyze_missing_values()
        except Exception as e:
            results['missing_values'] = {'error': f'Missing values analysis failed: {str(e)}', 'total_missing': 0}

        try:
            results['duplicates'] = self._analyze_duplicates()
        except Exception as e:
            results['duplicates'] = {'error': f'Duplicates analysis failed: {str(e)}', 'duplicate_count': 0}

        try:
            results['data_types'] = self._analyze_data_types()
        except Exception as e:
            results['data_types'] = {'error': f'Data types analysis failed: {str(e)}'}

        try:
            results['numerical_analysis'] = self._analyze_numerical_data()
        except Exception as e:
            results['numerical_analysis'] = {'error': f'Numerical analysis failed: {str(e)}'}

        try:
            results['categorical_analysis'] = self._analyze_categorical_data()
        except Exception as e:
            results['categorical_analysis'] = {'error': f'Categorical analysis failed: {str(e)}'}

        try:
            results['outliers'] = self._detect_outliers()
        except Exception as e:
            results['outliers'] = {'error': f'Outliers detection failed: {str(e)}'}

        try:
            results['correlations'] = self._analyze_correlations()
        except Exception as e:
            results['correlations'] = {'error': f'Correlation analysis failed: {str(e)}'}

        try:
            results['quality_score'] = self._calculate_quality_score()
        except Exception as e:
            results['quality_score'] = 50.0

        try:
            results['sample_data'] = self.df.head(10).to_dict('records')
        except Exception as e:
            results['sample_data'] = []

        try:
            results['column_names'] = list(self.df.columns)
        except Exception as e:
            results['column_names'] = []

        return results

    def _analyze_basic_info(self) -> Dict[str, Any]:
        return {
            'total_rows': int(len(self.df)),
            'total_columns': int(len(self.df.columns)),
            'memory_usage': f"{self.df.memory_usage(deep=True).sum() / 1024:.2f} KB",
            'columns': list(self.df.columns)
        }

    def _analyze_missing_values(self) -> Dict[str, Any]:
        missing_counts = self.df.isnull().sum()
        missing_percentages = (missing_counts / len(self.df) * 100).round(2)

        return {
            'total_missing': int(missing_counts.sum()),
            'missing_by_column': missing_counts.to_dict(),
            'missing_percentages': missing_percentages.to_dict(),
            'columns_with_missing': missing_counts[missing_counts > 0].index.tolist()
        }

    def _analyze_duplicates(self) -> Dict[str, Any]:
        duplicate_rows = self.df.duplicated().sum()
        duplicate_percentage = round(float(duplicate_rows / len(self.df) * 100), 2)

        return {
            'duplicate_count': int(duplicate_rows),
            'duplicate_percentage': float(duplicate_percentage),
            'unique_rows': int(len(self.df.drop_duplicates()))
        }

    def _analyze_data_types(self) -> Dict[str, Any]:
        type_counts = self.df.dtypes.value_counts()

        return {
            'type_distribution': {str(k): int(v) for k, v in type_counts.items()},
            'column_types': {col: str(dtype) for col, dtype in self.df.dtypes.items()}
        }

    def _analyze_numerical_data(self) -> Dict[str, Any]:
        numerical_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()

        if not numerical_cols:
            return {'message': 'No numerical columns found'}

        stats = self.df[numerical_cols].describe().to_dict()

        return {
            'numerical_columns': numerical_cols,
            'descriptive_stats': stats
        }

    def _analyze_categorical_data(self) -> Dict[str, Any]:
        categorical_cols = self.df.select_dtypes(include=['object', 'category']).columns.tolist()

        if not categorical_cols:
            return {'message': 'No categorical columns found'}

        category_info = {}
        for col in categorical_cols:
            try:
                unique_count = self.df[col].nunique()
                value_counts = self.df[col].value_counts().head(5)
                value_counts_dict = {str(k): int(v) for k, v in value_counts.items()}

                category_info[col] = {
                    'unique_count': int(unique_count),
                    'top_values': value_counts_dict
                }
            except Exception as e:
                category_info[col] = {
                    'unique_count': 0,
                    'top_values': {},
                    'error': f'Analysis failed: {str(e)}'
                }

        return {
            'categorical_columns': categorical_cols,
            'category_analysis': category_info
        }

    def _detect_outliers(self) -> Dict[str, Any]:
        numerical_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        outlier_info = {}

        for col in numerical_cols:
            try:
                numeric_data = pd.to_numeric(self.df[col], errors='coerce').dropna()

                if len(numeric_data) == 0:
                    outlier_info[col] = {'count': 0, 'percentage': 0.0, 'bounds': {'lower': 0.0, 'upper': 0.0}}
                    continue

                Q1 = numeric_data.quantile(0.25)
                Q3 = numeric_data.quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR

                outliers = numeric_data[(numeric_data < lower_bound) | (numeric_data > upper_bound)]
                percentage = round(float(len(outliers) / len(self.df) * 100), 2)

                outlier_info[col] = {
                    'count': int(len(outliers)),
                    'percentage': float(percentage),
                    'bounds': {'lower': float(lower_bound), 'upper': float(upper_bound)}
                }

            except Exception as e:
                outlier_info[col] = {
                    'count': 0,
                    'percentage': 0.0,
                    'bounds': {'lower': 0.0, 'upper': 0.0},
                    'error': f'Analysis failed: {str(e)}'
                }

        return outlier_info

    def _analyze_correlations(self) -> Dict[str, Any]:
        try:
            numerical_cols = []
            for col in self.df.columns:
                try:
                    numeric_data = pd.to_numeric(self.df[col], errors='coerce')
                    if not numeric_data.isna().all():
                        numerical_cols.append(col)
                except:
                    continue

            if len(numerical_cols) < 2:
                return {'message': 'Insufficient numerical columns for correlation analysis'}

            numeric_df = self.df[numerical_cols].copy()
            for col in numerical_cols:
                numeric_df[col] = pd.to_numeric(numeric_df[col], errors='coerce')

            correlation_matrix = numeric_df.corr()
            correlation_matrix = correlation_matrix.fillna(0)
            correlation_dict = correlation_matrix.to_dict()

            high_correlations = []
            for i, col1 in enumerate(numerical_cols):
                for j, col2 in enumerate(numerical_cols[i+1:], i+1):
                    try:
                        corr_value = correlation_dict[col1][col2]
                        if not pd.isna(corr_value) and abs(corr_value) > 0.7:
                            high_correlations.append({
                                'column1': col1,
                                'column2': col2,
                                'correlation': round(float(corr_value), 3)
                            })
                    except:
                        continue

            return {
                'correlation_matrix': correlation_dict,
                'high_correlations': high_correlations
            }

        except Exception as e:
            return {
                'message': f'Correlation analysis failed: {str(e)}',
                'correlation_matrix': {},
                'high_correlations': []
            }

    def _calculate_quality_score(self) -> float:
        try:
            score = 100

            # Missing values penalty
            missing_ratio = self.df.isnull().sum().sum() / (len(self.df) * len(self.df.columns))
            score -= missing_ratio * 30

            # Duplicate values penalty
            duplicate_ratio = self.df.duplicated().sum() / len(self.df)
            score -= duplicate_ratio * 20

            # Data type consistency bonus
            if len(self.df.select_dtypes(include=[np.number]).columns) > 0:
                score += 5

            return max(0, min(100, round(float(score), 1)))

        except Exception as e:
            return 50.0

class LLMAnalyzer:
    def __init__(self, provider: str, api_key: str = None):
        self.provider = provider
        self.api_key = api_key
        self._setup_client()

    def _setup_client(self):
        """Set up LLM client"""
        if self.provider == 'openai' and OPENAI_AVAILABLE:
            self.client = OpenAI(api_key=self.api_key)
        elif self.provider == 'gemini' and GEMINI_AVAILABLE:
            genai.configure(api_key=self.api_key)
            self.client = genai.GenerativeModel('gemini-2.5-flash')
        elif self.provider == 'claude' and ANTHROPIC_AVAILABLE:
            self.client = anthropic.Anthropic(api_key=self.api_key)
        elif self.provider == 'demo':
            self.client = None  # Demo mode doesn't need a client

    def analyze_data_quality(self, analysis_results: Dict[str, Any], filename: str) -> Dict[str, Any]:
        """Use LLM to analyze data quality and generate insights"""

        if self.provider == 'demo':
            return self._generate_demo_insights(analysis_results, filename)

        # Summarize analysis results for LLM
        summary = self._create_analysis_summary(analysis_results, filename)

        # Generate LLM prompt
        prompt = self._create_analysis_prompt(summary)

        try:
            # Call LLM API
            if self.provider == 'openai':
                response = self._call_openai(prompt)
            elif self.provider == 'gemini':
                response = self._call_gemini(prompt)
            elif self.provider == 'claude':
                response = self._call_claude(prompt)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")

            # Parse response
            parsed_response = self._parse_llm_response(response)

            return {
                'success': True,
                'insights': parsed_response,
                'provider': self.provider
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'provider': self.provider
            }

    def _generate_demo_insights(self, analysis: Dict[str, Any], filename: str) -> Dict[str, Any]:
        """Generate demo insights for demo mode"""
        quality_score = analysis.get('quality_score', 50)
        missing_count = analysis.get('missing_values', {}).get('total_missing', 0)
        duplicate_count = analysis.get('duplicates', {}).get('duplicate_count', 0)
        total_rows = analysis.get('basic_info', {}).get('total_rows', 0)
        total_cols = analysis.get('basic_info', {}).get('total_columns', 0)

        return {
            'success': True,
            'insights': {
                'executive_summary': f"Data quality analysis complete for '{filename}'. The dataset consists of {total_rows:,} rows and {total_cols} columns with a quality score of {quality_score:.1f} points.",
                'key_findings': [
                    f"Dataset contains {total_rows:,} rows and {total_cols} columns",
                    f"{missing_count:,} missing values detected" if missing_count > 0 else "No missing values - clean dataset",
                    f"{duplicate_count:,} duplicate rows found" if duplicate_count > 0 else "No duplicate data",
                    f"Data quality score: {quality_score:.1f}/100"
                ],
                'quality_assessment': {
                    'overall_rating': 'Excellent' if quality_score >= 80 else 'Good' if quality_score >= 60 else 'Needs Improvement',
                    'strengths': [
                        "Clear data structure",
                        "Valid data in most columns"
                    ] if quality_score >= 70 else ["Basic data structure present"],
                    'weaknesses': [
                        "Some missing values present" if missing_count > 0 else None,
                        "Duplicate data cleanup needed" if duplicate_count > 0 else None,
                        "Room for data quality improvement" if quality_score < 70 else None
                    ]
                },
                'detailed_analysis': {
                    'completeness': f"{missing_count:,} missing values detected. " + (
                        "High missing value ratio - review data collection process." if missing_count / (total_rows * total_cols) > 0.1
                        else "Overall high data completeness." if missing_count == 0
                        else "Small amount of missing values - manageable level."
                    ),
                    'consistency': f"{duplicate_count:,} duplicate rows found. " + (
                        "Duplicate removal required." if duplicate_count > 0
                        else "Excellent data consistency."
                    ),
                    'accuracy': "Data types and formats are generally well-structured.",
                    'validity': f"Overall quality score of {quality_score:.1f} points, indicating " + (
                        "excellent quality data." if quality_score >= 80
                        else "good quality data." if quality_score >= 60
                        else "data requiring improvement."
                    )
                },
                'recommendations': [
                    {
                        'priority': 'high',
                        'category': 'Missing Value Treatment',
                        'description': 'Replace or remove missing values using appropriate methods (mean, median, mode, etc.).',
                        'expected_impact': 'Improved data completeness and analysis accuracy'
                    } if missing_count > 0 else None,
                    {
                        'priority': 'medium',
                        'category': 'Duplicate Removal',
                        'description': 'Identify and remove duplicate rows to resolve data redundancy.',
                        'expected_impact': 'Enhanced data consistency and analysis efficiency'
                    } if duplicate_count > 0 else None,
                    {
                        'priority': 'low',
                        'category': 'Data Validation',
                        'description': 'Validate data types and ranges to identify anomalies.',
                        'expected_impact': 'Improved data reliability'
                    }
                ],
                'next_steps': [
                    "Establish missing value treatment strategy" if missing_count > 0 else "Build data quality monitoring system",
                    "Perform duplicate data removal" if duplicate_count > 0 else "Improve data collection process",
                    "Regular monitoring of data quality metrics"
                ]
            },
            'provider': 'demo'
        }

    def _create_analysis_summary(self, analysis: Dict[str, Any], filename: str) -> str:
        summary = f"""
Filename: {filename}
Data Overview:
- Total Rows: {analysis['basic_info']['total_rows']:,}
- Total Columns: {analysis['basic_info']['total_columns']}
- Memory Usage: {analysis['basic_info']['memory_usage']}

Data Quality Score: {analysis['quality_score']}/100

Missing Values Analysis:
- Total Missing: {analysis['missing_values']['total_missing']:,}
- Columns with Missing Values: {', '.join(analysis['missing_values']['columns_with_missing']) if analysis['missing_values']['columns_with_missing'] else 'None'}

Duplicates Analysis:
- Duplicate Rows: {analysis['duplicates']['duplicate_count']:,} ({analysis['duplicates']['duplicate_percentage']}%)

Data Type Distribution:
{json.dumps(analysis['data_types']['type_distribution'], indent=2, ensure_ascii=False)}
"""
        return summary

    def _create_analysis_prompt(self, summary: str) -> str:
        prompt = f"""
Please write a comprehensive quality analysis report for the following data.

{summary}

Please respond in the following JSON format:

{{
  "executive_summary": "Overall data quality summary (2-3 sentences)",
  "key_findings": [
    "Key finding 1",
    "Key finding 2",
    "Key finding 3"
  ],
  "quality_assessment": {{
    "overall_rating": "One of: Excellent/Good/Fair/Needs Improvement/Critical",
    "strengths": ["Strength 1", "Strength 2"],
    "weaknesses": ["Weakness 1", "Weakness 2"]
  }},
  "recommendations": [
    {{
      "priority": "high/medium/low",
      "category": "One of: Missing Value Treatment/Duplicate Removal/Outlier Handling/Data Validation",
      "description": "Specific improvement plan",
      "expected_impact": "Expected improvement effect"
    }}
  ]
}}

Please respond ONLY in valid JSON format. Write in English.
"""
        return prompt

    def _call_openai(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a data quality analysis expert. Write accurate and practical analysis reports in JSON format."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.7
        )
        return response.choices[0].message.content

    def _call_gemini(self, prompt: str) -> str:
        response = self.client.generate_content(prompt)
        return response.text

    def _call_claude(self, prompt: str) -> str:
        models_to_try = [
            "claude-3-5-sonnet-20241022",
            "claude-3-5-sonnet-20240620",
            "claude-3-sonnet-20240229",
            "claude-3-haiku-20240307"
        ]

        last_error = None
        for model in models_to_try:
            try:
                message = self.client.messages.create(
                    model=model,
                    max_tokens=2000,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                return message.content[0].text
            except Exception as model_error:
                last_error = model_error
                continue

        raise last_error

    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        try:
            if '```json' in response:
                start = response.find('```json') + 7
                end = response.find('```', start)
                json_str = response[start:end].strip()
            elif '{' in response and '}' in response:
                start = response.find('{')
                end = response.rfind('}') + 1
                json_str = response[start:end]
            else:
                json_str = response

            return json.loads(json_str)
        except json.JSONDecodeError:
            return {
                "executive_summary": "An error occurred while parsing the LLM response.",
                "key_findings": ["Response parsing error"],
                "quality_assessment": {
                    "overall_rating": "Unable to analyze",
                    "strengths": [],
                    "weaknesses": ["Response format error"]
                },
                "recommendations": [],
                "raw_response": response
            }

def read_uploaded_file(uploaded_file):
    """Safely read uploaded files"""
    try:
        if uploaded_file.name.lower().endswith('.csv'):
            # Read CSV file (try multiple encodings)
            encodings = ['utf-8', 'cp949', 'euc-kr', 'latin1', 'utf-16']
            df = None
            for encoding in encodings:
                try:
                    uploaded_file.seek(0)
                    df = pd.read_csv(uploaded_file, encoding=encoding, on_bad_lines='skip')
                    break
                except (UnicodeDecodeError, UnicodeError):
                    continue
            if df is None:
                raise ValueError("Unable to read CSV file. Please check the encoding.")
        else:
            # Handle Excel files
            uploaded_file.seek(0)
            df = None

            # Method 1: openpyxl engine
            try:
                df = pd.read_excel(uploaded_file, engine='openpyxl')
            except Exception:
                # Method 2: xlrd engine
                try:
                    uploaded_file.seek(0)
                    df = pd.read_excel(uploaded_file, engine='xlrd')
                except Exception:
                    # Method 3: Read without header
                    try:
                        uploaded_file.seek(0)
                        df = pd.read_excel(uploaded_file, engine='openpyxl', header=None)
                        if len(df) > 0:
                            df.columns = [f'Column_{i+1}' for i in range(len(df.columns))]
                    except Exception:
                        raise ValueError("Unable to read Excel file. The file may be corrupted or in an unsupported format.")

        if df is None or df.empty:
            raise ValueError("No readable data in the file.")

        # Data preprocessing
        original_shape = df.shape
        df = df.dropna(how='all')  # Remove rows with all NaN values
        df = df.dropna(axis=1, how='all')  # Remove columns with all NaN values

        # Clean column names
        df.columns = df.columns.astype(str).str.strip()

        # Handle duplicate column names
        cols = pd.Series(df.columns)
        for dup in cols[cols.duplicated()].unique():
            cols[cols[cols == dup].index.values.tolist()] = [dup + '_' + str(i) if i != 0 else dup for i in range(sum(cols == dup))]
        df.columns = cols

        # Handle empty column names
        df.columns = [f'Column_{i+1}' if not col or col.isspace() or col == 'nan' else col for i, col in enumerate(df.columns)]

        return df, {
            'original_shape': original_shape,
            'processed_shape': df.shape,
            'removed_empty_rows': original_shape[0] - df.shape[0],
            'removed_empty_cols': original_shape[1] - df.shape[1]
        }

    except Exception as e:
        raise e

def main():
    # Compact top header
    st.markdown('''
    <div class="top-header">
        <div class="header-content">
            <div class="logo">
                <i class="fas fa-chart-line" style="font-size: 1.5rem; color: #6366f1;"></i>
                <h1>Data Quality Pro for Serbia with AI</h1>
            </div>
            <div class="status-indicator">
                <i class="fas fa-robot" style="color: #10b981;"></i>
                <span>AI Analysis Ready</span>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)

    # Sidebar - AI Settings
    with st.sidebar:
        st.markdown('''
        <div class="sidebar-section">
            <h3><i class="fas fa-robot"></i> AI Analysis Settings</h3>
        </div>
        ''', unsafe_allow_html=True)

        # AI model selection
        ai_providers = [
            "🎯 Demo Mode (Recommended)",
            "🤖 OpenAI (ChatGPT)",
            "🧠 Google Gemini",
            "⚡ Anthropic Claude"
        ]
        selected_provider = st.selectbox(
            "🔮 Select AI Model:",
            ai_providers,
            help="Select the AI model to use for analysis"
        )

        # Provider mapping
        provider_mapping = {
            "🎯 Demo Mode (Recommended)": "demo",
            "🤖 OpenAI (ChatGPT)": "openai",
            "🧠 Google Gemini": "gemini",
            "⚡ Anthropic Claude": "claude"
        }

        ai_provider = provider_mapping[selected_provider]

        # Store AI provider in session state
        if 'ai_provider' not in st.session_state or st.session_state.ai_provider != ai_provider:
            st.session_state.ai_provider = ai_provider
            st.session_state.api_key = None  # Reset API key when provider changes

        api_key = None

        # API key input (if not demo mode)
        if ai_provider != "demo":
            api_key_input = st.text_input(
                f"🔑 {selected_provider} API Key:",
                type="password",
                help="Enter your API key to access advanced AI model analysis.",
                placeholder="Enter your API key...",
                value=st.session_state.get('api_key', '') if st.session_state.get('api_key') else ''
            )

            # Store API key in session state
            if api_key_input:
                st.session_state.api_key = api_key_input
                api_key = api_key_input

            if st.session_state.get('api_key'):
                st.markdown('''
                <div class="status-badge badge-success">
                    <i class="fas fa-check-circle"></i>API key configured!
                </div>
                ''', unsafe_allow_html=True)
            else:
                st.markdown('''
                <div class="status-badge badge-warning">
                    <i class="fas fa-exclamation-triangle"></i>Please enter API key
                </div>
                ''', unsafe_allow_html=True)
        else:
            st.markdown('''
            <div class="status-badge badge-success">
                <i class="fas fa-gift"></i>Demo mode available free without API key!
            </div>
            ''', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Analysis options
        st.markdown('''
        <div class="sidebar-section">
            <h3><i class="fas fa-cogs"></i> Analysis Options</h3>
        </div>
        ''', unsafe_allow_html=True)

        show_sample_data = st.checkbox("📋 Show Sample Data", value=True)
        show_detailed_stats = st.checkbox("📊 Show Detailed Statistics", value=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # System information
        st.markdown(f'''
        <div class="sidebar-section">
            <h3><i class="fas fa-info-circle"></i> System Status</h3>
            <div class="system-status">
                <div class="status-item {'available' if True else 'unavailable'}">
                    <i class="fas fa-circle"></i> Demo Mode
                </div>
                <div class="status-item {'available' if OPENAI_AVAILABLE else 'unavailable'}">
                    <i class="fas fa-circle"></i> OpenAI
                </div>
                <div class="status-item {'available' if GEMINI_AVAILABLE else 'unavailable'}">
                    <i class="fas fa-circle"></i> Gemini
                </div>
                <div class="status-item {'available' if ANTHROPIC_AVAILABLE else 'unavailable'}">
                    <i class="fas fa-circle"></i> Claude
                </div>
            </div>
        </div>
        ''', unsafe_allow_html=True)

    # Main content container start
    st.markdown('<div class="main-content">', unsafe_allow_html=True)

    # Main content - Single column layout
    # File upload area - Large drag and drop area
    uploaded_file = st.file_uploader(
        "📁 Drag and Drop Your Data File Here",
        type=['csv', 'xlsx', 'xls'],
        help="Maximum 200MB supported. Supports CSV and Excel formats.",
        label_visibility="visible"
    )

    # Display file info (only when uploaded)
    if uploaded_file:
        st.markdown(f'''
        <div class="file-info">
            <div class="file-details">
                <i class="fas fa-file-check" style="color: #10b981; font-size: 1.2rem;"></i>
                <div>
                    <strong>{uploaded_file.name}</strong>
                    <span style="color: #6b7280; font-size: 0.875rem;">({uploaded_file.size / 1024:.1f} KB)</span>
                </div>
            </div>
        </div>
        ''', unsafe_allow_html=True)

    # Start analysis when file is uploaded
    if uploaded_file is not None:
        try:
            # Read file
            with st.spinner("📖 Reading file..."):
                df, file_info = read_uploaded_file(uploaded_file)

            st.success(f"✅ File uploaded successfully! ({df.shape[0]:,} rows {df.shape[1]} columns)")

            # Display sample data
            if show_sample_data:
                st.markdown('<div class="card"><h3><i class="fas fa-eye icon primary"></i>Data Preview</h3></div>', unsafe_allow_html=True)
                st.dataframe(df.head(10), use_container_width=True)

            # Start analysis button
            st.markdown('<div class="mt-2"></div>', unsafe_allow_html=True)
            if st.button("🚀 Start Data Quality Analysis", type="primary", use_container_width=True, help="AI will comprehensively analyze the uploaded data"):

                # Data analysis
                with st.spinner("🔍 Analyzing data quality..."):
                    analyzer = DataQualityAnalyzer(df)
                    analysis_results = analyzer.analyze_comprehensive()

                # AI analysis (if API key exists or demo mode)
                llm_insights = {'success': False}
                current_ai_provider = st.session_state.get('ai_provider', 'demo')
                current_api_key = st.session_state.get('api_key', None)

                if current_ai_provider == "demo" or (current_ai_provider != "demo" and current_api_key):
                    with st.spinner("🧠 AI is generating insights..."):
                        try:
                            llm_analyzer = LLMAnalyzer(current_ai_provider, current_api_key)
                            llm_insights = llm_analyzer.analyze_data_quality(analysis_results, uploaded_file.name)

                            # Debug: Show if AI analysis failed
                            if not llm_insights.get('success'):
                                st.error(f"❌ AI analysis failed: {llm_insights.get('error', 'Unknown error')}")
                                st.info("💡 Tip: Check your API key and internet connection")
                        except Exception as e:
                            st.error(f"❌ AI analysis error: {str(e)}")
                            llm_insights = {'success': False, 'error': str(e)}
                else:
                    st.warning("⚠️ Please enter API key to use AI analysis.")

                # Display results
                display_analysis_results(analysis_results, llm_insights, df)

        except Exception as e:
            st.error(f"❌ File read error: {str(e)}")
            st.info("""
            **Solutions:**
            1. Save Excel file as CSV format and re-upload
            2. Remove merged cells or special formatting from file
            3. Ensure data starts from first row
            """)

    else:
        # Sample data option
        st.markdown('''
        <div class="demo-section">
            <div class="demo-content">
                <h3>Or Try with Sample Data</h3>
                <p>Test all features instantly with pre-prepared data</p>
            </div>
        </div>
        ''', unsafe_allow_html=True)

        if st.button("🎮 Try with Sample Data", type="secondary", use_container_width=True, help="Experience data quality analysis with pre-prepared sample data"):
            try:
                # Generate sample data
                with st.spinner("📊 Generating sample data..."):
                    np.random.seed(42)
                    sample_data = {
                        'Customer ID': range(1, 101),
                        'Name': [f'Customer{i}' for i in range(1, 101)],
                        'Age': np.random.normal(35, 10, 100).astype(int),
                        'Income': np.random.normal(50000, 15000, 100),
                        'Region': np.random.choice(['North', 'South', 'East', 'West', 'Central'], 100),
                        'Grade': np.random.choice(['A', 'B', 'C', 'D'], 100)
                    }

                    # Add some missing values and duplicates
                    sample_df = pd.DataFrame(sample_data)
                    sample_df.loc[10:15, 'Income'] = np.nan
                    sample_df.loc[20:22, 'Region'] = np.nan
                    sample_df = pd.concat([sample_df, sample_df.iloc[:5]], ignore_index=True)

                st.success(f"✅ Sample data generated! ({sample_df.shape[0]:,} rows {sample_df.shape[1]} columns)")

                # Sample data preview (always show regardless of sidebar settings)
                st.markdown('<div class="card"><h3><i class="fas fa-eye icon primary"></i>Sample Data Preview</h3></div>', unsafe_allow_html=True)
                st.dataframe(sample_df.head(10), use_container_width=True)

                # Start analysis button
                st.markdown('<div class="mt-2"></div>', unsafe_allow_html=True)
                if st.button("🚀 Start Sample Data Quality Analysis", type="primary", use_container_width=True, key="sample_analysis"):

                    # Sample data analysis
                    with st.spinner("🔍 Analyzing data quality..."):
                        analyzer = DataQualityAnalyzer(sample_df)
                        analysis_results = analyzer.analyze_comprehensive()

                    # AI analysis (use current settings)
                    llm_insights = {'success': False}
                    current_ai_provider = st.session_state.get('ai_provider', 'demo')
                    current_api_key = st.session_state.get('api_key', None)

                    if current_ai_provider == "demo" or (current_ai_provider != "demo" and current_api_key):
                        try:
                            with st.spinner("🧠 Generating AI insights..."):
                                llm_analyzer = LLMAnalyzer(current_ai_provider, current_api_key)
                                llm_insights = llm_analyzer.analyze_data_quality(analysis_results, "sample_data.csv")
                        except Exception as e:
                            st.warning(f"Skipping AI analysis: {str(e)}")
                            llm_insights = {'success': False, 'error': str(e)}
                    else:
                        st.warning("⚠️ Please enter API key to use AI analysis.")

                    # Display results
                    display_analysis_results(analysis_results, llm_insights, sample_df)

            except Exception as e:
                st.error(f"❌ Sample data generation error: {str(e)}")
                st.info("Please refresh the page and try again.")

def display_analysis_results(analysis_results, llm_insights, df):
    """Display analysis results - modern design"""

    st.markdown('<div class="section-spacing"></div>', unsafe_allow_html=True)

    # Display quality score - modern hero section
    quality_score = analysis_results.get('quality_score', 0)

    # Determine color and icon based on score
    if quality_score >= 80:
        score_color = "#10b981"
        score_icon = "fas fa-trophy"
        score_status = "Excellent Quality"
        score_emoji = "🏆"
    elif quality_score >= 60:
        score_color = "#f59e0b"
        score_icon = "fas fa-star"
        score_status = "Good Quality"
        score_emoji = "⭐"
    else:
        score_color = "#ef4444"
        score_icon = "fas fa-exclamation-triangle"
        score_status = "Needs Improvement"
        score_emoji = "🔧"

    st.markdown(f'''
    <div class="score-hero">
        <div class="score-content">
            <div class="score-circle" style="border-color: {score_color};">
                <div class="score-number" style="color: {score_color};">
                    {quality_score:.0f}
                </div>
                <div class="score-label">Score</div>
            </div>
            <div class="score-info">
                <h2>Data Quality Score</h2>
                <div class="score-status" style="color: {score_color};">
                    <i class="{score_icon}"></i>
                    {score_status}
                </div>
            </div>
        </div>
    </div>
    ''', unsafe_allow_html=True)

    # Key metrics grid using Streamlit native components
    basic_info = analysis_results.get('basic_info', {})
    missing_info = analysis_results.get('missing_values', {})
    duplicate_info = analysis_results.get('duplicates', {})

    # Debug: Check analysis results
    if 'error' in basic_info:
        st.error(f"Basic info analysis error: {basic_info['error']}")
        return

    # Display metrics in columns
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="📊 Total Rows",
            value=f"{basic_info.get('total_rows', 0):,}"
        )

    with col2:
        st.metric(
            label="📋 Total Columns",
            value=f"{basic_info.get('total_columns', 0)}"
        )

    with col3:
        missing_count = missing_info.get('total_missing', 0)
        st.metric(
            label="❓ Missing Values",
            value=f"{missing_count:,}",
            delta="Issue" if missing_count > 0 else "Clean",
            delta_color="inverse" if missing_count > 0 else "normal"
        )

    with col4:
        duplicate_count = duplicate_info.get('duplicate_count', 0)
        st.metric(
            label="📑 Duplicate Rows",
            value=f"{duplicate_count:,}",
            delta="Issue" if duplicate_count > 0 else "Clean",
            delta_color="inverse" if duplicate_count > 0 else "normal"
        )

    # Display detailed analysis results
    display_detailed_analysis(analysis_results, df)

    # Display AI insights
    if llm_insights.get('success') and 'insights' in llm_insights:
        st.markdown('''
        <div class="card">
            <h2><i class="fas fa-brain icon primary"></i>AI Analysis Insights</h2>
        </div>
        ''', unsafe_allow_html=True)

        insights = llm_insights['insights']

        # Summary
        if 'executive_summary' in insights:
            st.markdown(f'''
            <div class="card">
                <h3><i class="fas fa-clipboard-list icon success"></i>Summary</h3>
                <p style="margin: 0; line-height: 1.8; font-size: 1.1rem;">
                    {insights['executive_summary']}
                </p>
            </div>
            ''', unsafe_allow_html=True)

        # Key findings
        if 'key_findings' in insights:
            st.markdown('''
            <div class="card">
                <h3><i class="fas fa-search icon primary"></i>Key Findings</h3>
            </div>
            ''', unsafe_allow_html=True)

            for i, finding in enumerate(insights['key_findings'], 1):
                st.info(f"🔍 {finding}")

        # Quality assessment
        if 'quality_assessment' in insights:
            assessment = insights['quality_assessment']

            col1, col2 = st.columns(2)

            with col1:
                if 'strengths' in assessment and assessment['strengths']:
                    st.markdown('''
                    <div class="card">
                        <h4><i class="fas fa-thumbs-up icon success"></i>Strengths</h4>
                    </div>
                    ''', unsafe_allow_html=True)
                    for strength in assessment['strengths']:
                        if strength:
                            st.success(f"✅ {strength}")

            with col2:
                if 'weaknesses' in assessment and assessment['weaknesses']:
                    st.markdown('''
                    <div class="card">
                        <h4><i class="fas fa-tools icon warning"></i>Areas for Improvement</h4>
                    </div>
                    ''', unsafe_allow_html=True)
                    for weakness in assessment['weaknesses']:
                        if weakness:
                            st.warning(f"⚠️ {weakness}")

        # Recommendations
        if 'recommendations' in insights and insights['recommendations']:
            st.markdown('''
            <div class="card">
                <h3 style="color: #1a202c; margin-bottom: 1rem;">
                    <i class="fas fa-lightbulb icon" style="color: #f59e0b;"></i>AI Recommendations
                </h3>
            </div>
            ''', unsafe_allow_html=True)

            for i, rec in enumerate(insights['recommendations'], 1):
                if rec:
                    priority = rec.get('priority', 'medium')
                    category = rec.get('category', 'General')
                    description = rec.get('description', '')
                    impact = rec.get('expected_impact', 'Quality improvement')

                    # Priority emoji mapping
                    priority_emoji = {'high': '🔥', 'medium': '⭐', 'low': '🌱'}.get(priority, '⭐')

                    # Create expander with priority and category
                    with st.expander(f"{priority_emoji} **[{priority.upper()}]** {category}", expanded=(priority == 'high')):
                        st.write(f"**Description:** {description}")
                        st.write(f"**Expected Impact:** {impact}")

    # Visualizations - Modern design
    st.markdown('''
    <div class="card">
        <h2 style="color: #1a202c; margin-bottom: 2rem;">
            <i class="fas fa-chart-bar icon" style="color: #667eea;"></i>Data Quality Visualizations
        </h2>
    </div>
    ''', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        # Missing values distribution chart
        missing_data = missing_info.get('missing_by_column', {})
        if any(count > 0 for count in missing_data.values()):
            fig_missing = px.bar(
                x=list(missing_data.keys()),
                y=list(missing_data.values()),
                title="<b>Missing Values by Column</b>",
                labels={'x': 'Column Name', 'y': 'Missing Count'},
                color=list(missing_data.values()),
                color_continuous_scale=['#10b981', '#f59e0b', '#ef4444']
            )
            fig_missing.update_layout(
                height=400,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_family="Inter",
                title_font_size=16,
                title_font_color="#1a202c",
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor='rgba(0,0,0,0.1)'),
                margin=dict(t=50, r=20, b=20, l=20)
            )
            st.plotly_chart(fig_missing, use_container_width=True)
        else:
            st.markdown('''
            <div class="card" style="text-align: center; padding: 3rem 2rem;">
                <i class="fas fa-check-circle" style="font-size: 3rem; color: #10b981; margin-bottom: 1rem; display: block;"></i>
                <h3 style="color: #10b981; margin: 0;">No Missing Values!</h3>
                <p style="color: #64748b; margin: 0.5rem 0 0 0;">Perfect data completeness</p>
            </div>
            ''', unsafe_allow_html=True)

    with col2:
        # Data type distribution pie chart
        type_distribution = analysis_results.get('data_types', {}).get('type_distribution', {})
        if type_distribution:
            fig_types = px.pie(
                values=list(type_distribution.values()),
                names=list(type_distribution.keys()),
                title="<b>Data Type Distribution</b>",
                color_discrete_sequence=['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe']
            )
            fig_types.update_layout(
                height=400,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_family="Inter",
                title_font_size=16,
                title_font_color="#1a202c",
                margin=dict(t=50, r=20, b=20, l=20),
                showlegend=True,
                legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.05)
            )
            st.plotly_chart(fig_types, use_container_width=True)

    # Detailed statistics (optional)
    if st.session_state.get('show_detailed_stats', True):
        with st.expander("📊 View Detailed Statistics"):

            # Numerical data statistics
            numerical_analysis = analysis_results.get('numerical_analysis', {})
            if 'descriptive_stats' in numerical_analysis:
                st.subheader("🔢 Numerical Data Statistics")
                stats_df = pd.DataFrame(numerical_analysis['descriptive_stats']).T
                st.dataframe(stats_df, use_container_width=True)

            # Categorical data analysis
            categorical_analysis = analysis_results.get('categorical_analysis', {})
            if 'category_analysis' in categorical_analysis:
                st.subheader("🏷️ Categorical Data Analysis")
                for col, info in categorical_analysis['category_analysis'].items():
                    if isinstance(info, dict) and 'unique_count' in info:
                        st.markdown(f"**{col}**: {info['unique_count']} unique values")
                        if 'top_values' in info and info['top_values']:
                            top_vals = ", ".join([f"{k}({v})" for k, v in list(info['top_values'].items())[:3]])
                            st.markdown(f"Top values: {top_vals}")

    # PDF report download - Modern design
    if REPORTLAB_AVAILABLE:
        st.markdown('''
        <div class="card">
            <h2 style="color: #1a202c; margin-bottom: 1.5rem;">
                <i class="fas fa-file-pdf icon" style="color: #ef4444;"></i>Download Analysis Report
            </h2>
            <div class="highlight-box">
                <p style="margin: 0; line-height: 1.6;">
                    <i class="fas fa-download icon" style="color: #667eea;"></i>
                    Download a professional report containing complete analysis results and AI insights in PDF format
                </p>
            </div>
        </div>
        ''', unsafe_allow_html=True)

        if st.button("📑 Generate PDF Report", type="secondary", use_container_width=True, help="Generate a professional PDF report containing all analysis results"):
            with st.spinner("📄 Generating PDF report..."):
                try:
                    # Generate PDF (simple version)
                    pdf_buffer = generate_pdf_report(analysis_results, llm_insights,
                                                   uploaded_file.name if 'uploaded_file' in locals() else "sample_data.csv")

                    st.download_button(
                        label="📥 Download PDF",
                        data=pdf_buffer,
                        file_name=f"data_quality_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                        type="primary"
                    )

                    st.markdown('''
                    <div class="metric-card success-card">
                        <p style="margin: 0; color: #059669; font-weight: 600;">
                            <i class="fas fa-check-circle icon"></i>PDF report generated successfully!
                        </p>
                    </div>
                    ''', unsafe_allow_html=True)
                except Exception as e:
                    st.markdown(f'''
                    <div class="metric-card error-card">
                        <p style="margin: 0; color: #dc2626; font-weight: 600;">
                            <i class="fas fa-exclamation-triangle icon"></i>PDF generation error: {str(e)}
                        </p>
                    </div>
                    ''', unsafe_allow_html=True)
    else:
        st.markdown('''
        <div class="card">
            <h3 style="color: #1a202c; margin-bottom: 1rem;">
                <i class="fas fa-info-circle icon" style="color: #f59e0b;"></i>PDF Report Feature
            </h3>
            <div class="highlight-box">
                <p style="margin: 0; line-height: 1.6;">
                    <i class="fas fa-package icon" style="color: #667eea;"></i>
                    To use PDF report feature, please install the reportlab package:<br>
                    <code style="background: #f1f5f9; padding: 0.25rem 0.5rem; border-radius: 4px; color: #1a202c;">
                        pip install reportlab
                    </code>
                </p>
            </div>
        </div>
        ''', unsafe_allow_html=True)

def generate_pdf_report(analysis_results, llm_insights, filename):
    """Generate simple PDF report"""
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.pagesizes import letter
    import io

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph("Data Quality Analysis Report", styles['Title']))
    story.append(Spacer(1, 12))

    # Basic info
    basic_info = analysis_results.get('basic_info', {})
    story.append(Paragraph(f"Filename: {filename}", styles['Normal']))
    story.append(Paragraph(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Paragraph(f"Total Rows: {basic_info.get('total_rows', 0):,}", styles['Normal']))
    story.append(Paragraph(f"Total Columns: {basic_info.get('total_columns', 0)}", styles['Normal']))
    story.append(Paragraph(f"Quality Score: {analysis_results.get('quality_score', 0):.1f}/100", styles['Normal']))
    story.append(Spacer(1, 20))

    # AI insights
    if llm_insights.get('success') and 'insights' in llm_insights:
        insights = llm_insights['insights']

        story.append(Paragraph("AI Analysis Summary", styles['Heading2']))
        story.append(Paragraph(insights.get('executive_summary', ''), styles['Normal']))
        story.append(Spacer(1, 12))

        if 'key_findings' in insights:
            story.append(Paragraph("Key Findings", styles['Heading3']))
            for finding in insights['key_findings']:
                story.append(Paragraph(f"• {finding}", styles['Normal']))
            story.append(Spacer(1, 12))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def display_detailed_analysis(analysis_results, df):
    """Display detailed analysis results in card format"""

    # Missing values analysis
    missing_info = analysis_results.get('missing_values', {})
    if missing_info.get('total_missing', 0) > 0:
        st.markdown('''
        <div class="card">
            <h3><i class="fas fa-question-circle icon warning"></i>Missing Values Analysis</h3>
        </div>
        ''', unsafe_allow_html=True)

        missing_df = pd.DataFrame({
            'Column Name': list(missing_info.get('missing_by_column', {}).keys()),
            'Missing Count': list(missing_info.get('missing_by_column', {}).values()),
            'Missing Ratio (%)': list(missing_info.get('missing_percentages', {}).values())
        })
        missing_df = missing_df[missing_df['Missing Count'] > 0].sort_values('Missing Count', ascending=False)
        if not missing_df.empty:
            st.dataframe(missing_df, use_container_width=True)
    else:
        st.success("✅ No missing values!")

    # Data type analysis
    data_types = analysis_results.get('data_types', {})
    if data_types and 'column_types' in data_types:
        st.markdown('''
        <div class="card">
            <h3><i class="fas fa-list icon primary"></i>Data Type Analysis</h3>
        </div>
        ''', unsafe_allow_html=True)

        type_df = pd.DataFrame({
            'Column Name': list(data_types['column_types'].keys()),
            'Data Type': list(data_types['column_types'].values())
        })
        st.dataframe(type_df, use_container_width=True)

    # Numerical data analysis
    numerical_analysis = analysis_results.get('numerical_analysis', {})
    if numerical_analysis and 'numerical_columns' in numerical_analysis:
        numerical_cols = numerical_analysis['numerical_columns']
        if numerical_cols:
            st.markdown('''
            <div class="card">
                <h3><i class="fas fa-calculator icon success"></i>Numerical Data Analysis</h3>
            </div>
            ''', unsafe_allow_html=True)

            if 'statistics' in numerical_analysis:
                stats_df = pd.DataFrame(numerical_analysis['statistics']).round(2)
                st.dataframe(stats_df, use_container_width=True)

    # Categorical data analysis
    categorical_analysis = analysis_results.get('categorical_analysis', {})
    if categorical_analysis and 'categorical_columns' in categorical_analysis:
        categorical_cols = categorical_analysis['categorical_columns']
        if categorical_cols:
            st.markdown('''
            <div class="card">
                <h3><i class="fas fa-tags icon primary"></i>Categorical Data Analysis</h3>
            </div>
            ''', unsafe_allow_html=True)

            col1, col2 = st.columns(2)
            for i, col in enumerate(categorical_cols[:4]):  # Display max 4 columns
                with col1 if i % 2 == 0 else col2:
                    unique_count = df[col].nunique()
                    st.metric(f"{col}", f"{unique_count} unique values")

    # Main content container end
    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()
