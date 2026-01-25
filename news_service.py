import requests
import google.generativeai as genai
import streamlit as st

# 1. SecretsからAPIキーを取得
NEWS_API_KEY = st.secrets["NEWS_API_KEY"]
GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]

# 2. Geminiの初期設定
genai.configure(api_key=GEMINI_API_KEY)

def get_latest_news(keyword):
    """
    News APIを使用して最新ニュースを取得する
    """
    if not keyword:
        return []

    # 【修正1】language=jp を ja に変更
    url = f"https://newsapi.org/v2/everything?q={keyword}&language=ja&sortBy=publishedAt&pageSize=3&apiKey={NEWS_API_KEY}"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        if data.get("status") != "ok":
            st.error(f"News API Error: {data.get('message')}")
            return []
            
        return data.get("articles", [])
    except Exception as e:
        st.error(f"リクエストエラー: {e}")
        return []

def summarize_with_gemini(title, content):
    """
    Geminiを使用してニュース記事を要約（解説）する
    """
    try:
        # 【修正2】モデルを最新の gemini-1.5-flash に変更
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # 内容が空の場合の安全策
        safe_content = content if (content and len(content) > 10) else "本文情報なし"
        
        # 【修正3】NewsAPIの短い本文でも自然な回答になるようプロンプトを調整
        prompt = f"""
        あなたは優秀なニュース解説者です。
        以下のニュースの「タイトル」と「冒頭文」を読み、そのニュースがどのようなトピックなのかを日本語で簡潔に解説してください。
        
        制約事項:
        - 3行以内で記述すること。
        - 「リンク先を参照」などの文言は含めず、そこにある情報だけで構成すること。
        - 冒頭文が短い場合は、タイトルから内容を推測して補完すること。
        
        【タイトル】: {title}
        【冒頭文】: {safe_content}
        """
        
        response = model.generate_content(prompt)
        
        if response and response.text:
            return response.text
        else:
            return "要約を生成できませんでした。"

    except Exception as e:
        error_msg = str(e)
        if "404" in error_msg:
            return "モデルエラー: gemini-1.5-flash が見つかりません。APIキーを確認してください。"
        return f"要約エラーが発生しました: {error_msg}"