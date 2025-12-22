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

    #pageSize=3 で取得件数を制限
    url = f"https://newsapi.org/v2/everything?q={keyword}&language=jp&pageSize=3&apiKey={NEWS_API_KEY}"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        # API側のエラーチェック
        if data.get("status") != "ok":
            st.error(f"News API Error: {data.get('message')}")
            return []
            
        return data.get("articles", [])
    except Exception as e:
        st.error(f"リクエストエラー: {e}")
        return []

def summarize_with_gemini(title, content):
    """
    Geminiを使用してニュース記事を要約する
    """
    # 3. モデルの指定方法を修正 (404対策)
    # 名前は 'gemini-1.5-flash' 固定にします
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # 内容がNoneまたは非常に短い場合の補完
        safe_content = content if (content and len(content) > 10) else "詳細内容はリンク先を参照してください。"
        
        prompt = f"""
        以下のニュース記事の内容を日本語で3行以内で要約してください。
        
        【タイトル】: {title}
        【本文】: {safe_content}
        """
        
        # 生成実行
        response = model.generate_content(prompt)
        
        # 生成されたテキストを返す
        if response and response.text:
            return response.text
        else:
            return "要約を生成できませんでした。"

    except Exception as e:
        # エラーが発生した場合、詳細なメッセージを返す
        error_msg = str(e)
        if "404" in error_msg:
            return "要約エラー: モデルが見つかりません。requirements.txtとRebootを確認してください。"
        return f"要約エラーが発生しました: {error_msg}"