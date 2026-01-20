# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import sqlite3
import os

# --- 設定 ---
DB_NAME = r"rainfall.db"

# ページの設定（タブに表示される名前やレイアウト）
st.set_page_config(page_title="雨量モニタリング", layout="wide")

# データベースからデータを読み込む関数
def load_data(selected_date):
    # DBが存在するかチェック
    if not os.path.exists(DB_NAME):
        st.error(f"データベースファイル '{DB_NAME}' が見つかりません。")
        return pd.DataFrame()
        
    conn = sqlite3.connect(DB_NAME)
    # 選択された日付に一致するデータを取得するSQL
    query = f"""
        SELECT datetime, temp, rainfall 
        FROM rainfall_records 
        WHERE date(datetime) = '{selected_date}'
        ORDER BY datetime ASC
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# --- 画面レイアウト ---
st.title("🌧️ 雨量データ・可視化サイト")

# サイドバーで日付を選択
st.sidebar.header("表示設定")
# 初期値として2025年8月7日を設定（データがある日を選択してください）
selected_date = st.sidebar.date_input("表示する日付を選択", value=pd.to_datetime("2025-08-07"))

# データの取得
df = load_data(selected_date)

if not df.empty:
    # グラフ表示用にdatetime列を日時に変換
    df['datetime'] = pd.to_datetime(df['datetime'])
    
    # メトリクス（数字）の表示
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("1日の総雨量", f"{df['rainfall'].sum():.2f} mm")
    with col2:
        st.metric("最高気温", f"{df['temp'].max():.1f} ℃")
    with col3:
        st.metric("データ点数", f"{len(df)} 件")

    # メイングラフ
    st.subheader(f"{selected_date} の雨量推移 (30秒間隔)")
    # 横軸：datetime, 縦軸：rainfall
    st.line_chart(df.set_index('datetime')['rainfall'])

    # 気温のグラフ（任意）
    if st.checkbox("気温グラフを表示"):
        st.line_chart(df.set_index('datetime')['temp'])

    # 表形式での表示
    if st.checkbox("生データを表示"):
        st.dataframe(df)
else:
    st.warning(f"{selected_date} のデータはデータベースに登録されていません。")