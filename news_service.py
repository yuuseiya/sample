import requests
import google.generativeai as genai
import streamlit as st
import urllib.parse

# 1. APIキーの読み込み（secrets.tomlを使用）
try:
    NEWS_API_KEY = st.secrets["NEWS_API_KEY"]
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    st.error("【設定エラー】secrets.toml が見つからないか、キーが設定されていません。")
    st.stop()

# 2. Gemini設定
genai.configure(api_key=GEMINI_API_KEY)

def get_latest_news(keyword):
    """
    テストで成功したロジックをベースにしたニュース取得関数
    """
    if not keyword:
        return []

    # 日本語キーワードのエンコード（これが重要でした）
    encoded_keyword = urllib.parse.quote(keyword)

    # 取得成功率を高めるため、条件を少し広げて設定しています
    # language=ja を指定しつつ、sortByは新しい順(publishedAt)または関連順(relevance)
    url = f"https://newsapi.org/v2/everything?q={encoded_keyword}&language=ja&sortBy=publishedAt&pageSize=3&apiKey={NEWS_API_KEY}"
    
    try:
        response = requests.get(url)
        data = response.json()

        if response.status_code != 200:
            st.error(f"News API エラー: {data.get('message')}")
            return []

        articles = data.get("articles", [])
        
        # タイトルがある記事だけを返す
        valid_articles = [a for a in articles if a.get('title')]
        
        if not valid_articles:
            # 念のためログを出す（ユーザーには見えなくても良いが、デバッグ用に残す）
            print(f"記事が見つかりませんでした。検索語: {keyword}")
            
        return valid_articles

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
        target_text = content if (content and len(content) > 10) else "（本文なし）"
        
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