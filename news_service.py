import requests
import google.generativeai as genai
import streamlit as st
import urllib.parse

# ---------------------------------------------------------
# 1. 安全なAPIキーの読み込み（secrets.tomlを使用）
# ---------------------------------------------------------
try:
    NEWS_API_KEY = st.secrets["NEWS_API_KEY"]
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    st.error("【設定エラー】secrets.toml が見つからないか、APIキーが設定されていません。")
    st.stop()

# 2. Gemini設定
genai.configure(api_key=GEMINI_API_KEY)

def get_latest_news(keyword):
    """
    secretsのキーを使い、最適な条件でニュースを取得する
    """
    if not keyword:
        return []

    # 日本語検索のためのエンコード
    encoded_keyword = urllib.parse.quote(keyword)

    # 【重要修正】
    # sortBy=relevance（関連度順）にすることで、ヒット率を最大化します。
    # ※ publishedAt（最新順）だと、無料プランでは日本語記事がヒットしにくい仕様があるため。
    url = f"https://newsapi.org/v2/everything?q={encoded_keyword}&language=ja&sortBy=relevance&pageSize=3&apiKey={NEWS_API_KEY}"
    
    try:
        response = requests.get(url)
        data = response.json()

        if response.status_code != 200:
            st.error(f"News API Error: {data.get('message')}")
            return []

        articles = data.get("articles", [])
        
        # タイトルがある有効な記事だけを返す
        return [a for a in articles if a.get('title')]

    except Exception as e:
        st.error(f"通信エラー: {e}")
        return []

def summarize_with_gemini(title, content):
    """
    Geminiを使ってニュースを要約する
    """
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # コンテンツが空の場合の対策
        target_text = content if (content and len(content) > 10) else "（本文情報なし）"
        
        prompt = f"""
        以下のニュースの「タイトル」と「冒頭文」を読み、3行以内の日本語で簡潔に要約してください。
        
        【タイトル】: {title}
        【冒頭文】: {target_text}
        """
        
        response = model.generate_content(prompt)
        
        # 安全フィルター等でブロックされた場合のガード処理
        if response.candidates and response.candidates[0].content.parts:
            return response.text
        else:
            return "※ AIの安全基準により要約できませんでした。"

    except Exception as e:
        return f"要約エラー: {str(e)}"