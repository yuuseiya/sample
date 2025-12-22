import requests
import google.generativeai as genai
import streamlit as st

# Secretsからキーを読み込む
NEWS_API_KEY = st.secrets["NEWS_API_KEY"]
GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]

# Geminiの設定
genai.configure(api_key=GEMINI_API_KEY)

# 【ここを修正】もっとも標準的な名前に固定します
model = genai.GenerativeModel('gemini-1.5-flash')

def get_latest_news(keyword):
    """News APIでニュースを取得する"""
    url = f"https://newsapi.org/v2/everything?q={keyword}&language=jp&pageSize=3&apiKey={NEWS_API_KEY}"
    response = requests.get(url)
    data = response.json()
    return data.get("articles", [])

def summarize_with_gemini(title, content):
    """Geminiでニュースを要約する"""
    # 記事が空っぽの場合の対策
    text_to_summarize = f"タイトル: {title}\n内容: {content}"
    prompt = f"以下のニュース記事を3行以内で要約してください。\n\n{text_to_summarize}"
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        # エラーが出た場合、原因を表示するようにします
        return f"要約エラーが発生しました: {str(e)}"