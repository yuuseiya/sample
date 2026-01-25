import requests
import google.generativeai as genai
import streamlit as st
import urllib.parse  # URLエンコード用に追加

# 1. APIキーの取得とエラーハンドリング
try:
    NEWS_API_KEY = st.secrets["NEWS_API_KEY"]
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception as e:
    st.error("【設定エラー】secrets.toml が見つからないか、APIキーが設定されていません。")
    st.stop()

# 2. Geminiの初期設定
genai.configure(api_key=GEMINI_API_KEY)

def get_latest_news(keyword):
    """
    News APIを使用して最新ニュースを取得する
    """
    if not keyword:
        return []

    # 日本語キーワードをURLで使える形式に変換
    encoded_keyword = urllib.parse.quote(keyword)

    # language=ja は必須ではないが、日本語記事に絞るために維持
    url = f"https://newsapi.org/v2/everything?q={encoded_keyword}&language=ja&sortBy=publishedAt&pageSize=3&apiKey={NEWS_API_KEY}"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        # エラーチェック
        if data.get("status") != "ok":
            st.error(f"News API Error: {data.get('message')}")
            return []
            
        articles = data.get("articles", [])
        # タイトルがない記事を除外して返す
        return [a for a in articles if a.get('title')]

    except Exception as e:
        st.error(f"通信エラーが発生しました: {e}")
        return []

def summarize_with_gemini(title, content):
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # コンテンツが空、または短すぎる場合の対策
        safe_content = content if (content and len(content) > 10) else "本文情報なし（タイトルから推測してください）"
        
        prompt = f"""
        あなたは優秀なニュース解説者です。
        以下のニュースの「タイトル」と「冒頭文」を読み、そのニュースがどのようなトピックなのかを日本語で簡潔に解説してください。
        
        制約事項:
        - 3行以内で記述すること。
        - リンク先を参照などの文言は含めないこと。
        
        【タイトル】: {title}
        【冒頭文】: {safe_content}
        """
        
        response = model.generate_content(prompt)
        
        # 安全フィルター等でブロックされた場合のチェック
        if response.candidates and response.candidates[0].content.parts:
            return response.text
        else:
            return "※ AIの安全基準により、この記事の要約は生成できませんでした。"

    except Exception as e:
        return f"要約生成中にエラーが発生しました: {str(e)}"