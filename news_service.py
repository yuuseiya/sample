import requests
import google.generativeai as genai
import streamlit as st

# 1. Secretsからキーを読み込む
NEWS_API_KEY = st.secrets["NEWS_API_KEY"]
GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]

# 2. Geminiの設定
genai.configure(api_key=GEMINI_API_KEY)

def get_latest_news(keyword):
    """News APIでニュースを取得する"""
    # 検索キーワードが空の場合の対策
    if not keyword:
        return []
        
    url = f"https://newsapi.org/v2/everything?q={keyword}&language=jp&pageSize=3&apiKey={NEWS_API_KEY}"
    try:
        response = requests.get(url)
        data = response.json()
        return data.get("articles", [])
    except Exception as e:
        st.error(f"ニュース取得エラー: {e}")
        return []

def summarize_with_gemini(title, content):
    """Geminiでニュースを要約する"""
    # 3. モデルの初期化を関数内で行う（最新バージョンへの対応を確実に）
    # モデル名を 'gemini-1.5-flash' に固定（models/ は不要）
    try:
        model = genai.GenerativeModel(model_name='gemini-1.5-flash')
        
        # 内容が薄い（Noneや空文字）場合のガード
        text_body = content if content else "内容なし"
        prompt = f"以下のニュース記事を3行以内で要約してください。\n\nタイトル: {title}\n内容: {text_body}"
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        # エラーメッセージをより詳細に表示
        return f"要約エラーが発生しました: {str(e)}"