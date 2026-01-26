import requests
import google.generativeai as genai
import streamlit as st
import urllib.parse

# 1. APIキーの読み込み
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
    死んでいるtop-headlinesを避け、生きているeverythingエンドポイントを使う
    """
    if not keyword:
        return []

    # 日本語キーワードをURL用に変換
    encoded_keyword = urllib.parse.quote(keyword)

    # 【重要設定】
    # 1. everythingエンドポイントを使用（テストBで成功したやつ）
    # 2. sortBy=relevance（関連度順）に固定。
    #    ※ publishedAt（最新順）だと、無料版は直近の記事がインデックスされておらず0件になることが多い。
    # 3. language=ja で日本語記事に絞る
    url = f"https://newsapi.org/v2/everything?q={encoded_keyword}&language=ja&sortBy=relevance&pageSize=3&apiKey={NEWS_API_KEY}"
    
    try:
        response = requests.get(url)
        data = response.json()

        if response.status_code != 200:
            st.error(f"API Error: {data.get('message')}")
            return []

        articles = data.get("articles", [])
        
        # タイトルがある記事だけを返す
        return [a for a in articles if a.get('title')]

    except Exception as e:
        st.error(f"通信エラー: {e}")
        return []

def summarize_with_gemini(title, content):
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        target_text = content if (content and len(content) > 10) else "（本文情報なし）"
        
        prompt = f"""
        以下のニュースの「タイトル」と「冒頭文」を読み、3行以内の日本語で簡潔に要約してください。
        
        【タイトル】: {title}
        【冒頭文】: {target_text}
        """
        
        response = model.generate_content(prompt)
        
        if response.candidates and response.candidates[0].content.parts:
            return response.text
        else:
            return "※ AIの安全基準により要約できませんでした。"

    except Exception as e:
        return f"要約エラー: {str(e)}"