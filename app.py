import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import os

# アイコンのパス
icon_path = os.path.join(os.path.dirname(__file__), "icon.jpg")

# 画面設定
st.set_page_config(
    page_title="FIRE Roadmap", 
    page_icon=icon_path if os.path.exists(icon_path) else "⛩️", 
    layout="wide",
    initial_sidebar_state="collapsed"
)

# モバイル・タブレット向けのカスタムCSS
st.markdown("""
    <style>
    /* 全体の背景色 */
    .stApp {
        background-color: #f0f2f6;
    }
    /* メトリクスのカード風デザイン */
    [data-testid="stMetric"] {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        border: 1px solid #e0e0e0;
    }
    /* ボタンや入力のタッチターゲット調整 */
    .stNumberInput input {
        font-size: 16px !important; /* iOSでズームされないように16px以上に */
    }
    /* スマホでの余白調整 */
    @media (max-width: 640px) {
        .main .block-container {
            padding-top: 2rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
    </style>
    """, unsafe_allow_html=True)

# タイトルとロゴ
col_title, col_logo = st.columns([4, 1])
with col_title:
    st.title("⛩️ FIREロードマップ")
with col_logo:
    if os.path.exists(icon_path):
        st.image(icon_path, width=80)

# 入力セクション (サイドバー + メイン画面上部)
with st.sidebar:
    st.header("📋 基本設定")
    curr_age = st.number_input("現在の年齢", value=29, step=1)
    curr_month = st.number_input("現在の月数", value=8, min_value=0, max_value=11)
    target_age = st.number_input("FIRE目標年齢", value=45, min_value=curr_age + 1, step=1)
    
    st.header("⚙️ 運用設定")
    yield_rate = st.number_input("想定運用利回り (%)", value=4.0, step=0.1) / 100
    target_asset = st.number_input(f"{target_age}歳目標額 (円)", value=75000000, step=1000000)

# メイン画面での資産入力 (Expanderでスッキリさせる)
with st.expander("💰 現在の資産状況を入力（タップで開く）", expanded=False):
    col_a, col_b = st.columns(2)
    with col_a:
        ideco = st.number_input("iDeCo等", value=2000000, step=10000)
        savings_hub = st.number_input("夫貯金", value=3000000, step=10000)
        savings_wife = st.number_input("妻貯金", value=3000000, step=10000)
        savings_family = st.number_input("家族貯金", value=5000000, step=10000)
    with col_b:
        acct_family = st.number_input("家族口座", value=1000000, step=10000)
        child1 = st.number_input("子供貯金①", value=500000, step=10000)
        child2 = st.number_input("子供貯金②", value=500000, step=10000)
        nisa_hub = st.number_input("夫NISA", value=2000000, step=10000)

# 計算ロジック
total_assets = (ideco + savings_hub + savings_wife + savings_family + 
                acct_family + child1 + child2 + nisa_hub)

remaining_months = (target_age - curr_age) * 12 - curr_month
monthly_yield = (1 + yield_rate) ** (1/12) - 1

if remaining_months > 0:
    if monthly_yield > 0:
        fv_factor = (1 + monthly_yield) ** remaining_months
        monthly_saving = (target_asset - total_assets * fv_factor) * monthly_yield / (fv_factor - 1)
    else:
        monthly_saving = (target_asset - total_assets) / remaining_months
else:
    monthly_saving = 0

shortfall = max(0, target_asset - total_assets)

# サマリー表示
st.subheader("📊 進捗サマリー")
m_col1, m_col2 = st.columns(2)
with m_col1:
    st.metric(f"🏃 {target_age}歳まで残り", f"{remaining_months} ヶ月")
    st.metric("💡 毎月の積立目安", f"{max(0, monthly_saving) / 10000:,.1f} 万円")
with m_col2:
    st.metric("🎯 不足額", f"{shortfall / 10000:,.0f} 万円")
    st.metric("🏦 現在の総資産", f"{total_assets / 10000:,.0f} 万円")

st.divider()

# タブ表示 (スマホでの縦長対策)
tab1, tab2 = st.tabs(["📈 グラフ", "📅 年次データ"])

with tab1:
    # 資産推移データの作成
    months = np.arange(remaining_months + 1)
    asset_trend = []
    for m in months:
        if monthly_yield > 0:
            fv_pv = total_assets * (1 + monthly_yield) ** m
            fv_pmt = max(0, monthly_saving) * ((1 + monthly_yield) ** m - 1) / monthly_yield
            val = fv_pv + fv_pmt
        else:
            val = total_assets + max(0, monthly_saving) * m
        asset_trend.append(val)

    df_trend = pd.DataFrame({
        '月数': months,
        '年齢': curr_age + (curr_month + months) // 12,
        '想定資産額': asset_trend
    })

    fig = go.Figure()
    fig.add_shape(type="line", x0=0, y0=target_asset, x1=remaining_months, y1=target_asset,
                  line=dict(color="Red", width=2, dash="dash"), name="目標")
    fig.add_trace(go.Scatter(
        x=df_trend['月数'], y=df_trend['想定資産額'], mode='lines', name='予測',
        line=dict(color='#1f77b4', width=3),
        hovertemplate="%{y:,.0f}円<extra></extra>"
    ))
    fig.update_layout(
        margin=dict(l=20, r=20, t=20, b=20),
        height=350,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        yaxis=dict(showgrid=True, gridcolor='lightgrey'),
        xaxis=dict(showgrid=False),
        template="plotly_white"
    )
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

with tab2:
    st.markdown("##### 年齢ごとの資産目標予測 ♡")
    df_yearly = df_trend[df_trend['月数'] % 12 == 0].copy()
    df_yearly['資産額'] = (df_yearly['想定資産額'] / 10000).map('{:,.0f} 万円'.format)
    st.dataframe(df_yearly[['年齢', '資産額']].rename(columns={'年齢': '年齢 (歳)'}), use_container_width=True)

st.caption("※ iOS/Androidで「ホーム画面に追加」すると便利です♡")
