import requests
import google.generativeai as genai
import streamlit as st
import urllib.parse

# 1. APIキーの読み込み
try:
    NEWS_API_KEY = st.secrets["NEWS_API_KEY"]
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    st.error("【設定エラー】SecretsにAPIキーが設定されていません。")
    st.stop()

# 2. Gemini設定
genai.configure(api_key=GEMINI_API_KEY)

def fetch_from_api(url):
    """APIを叩いて記事リストを返す共通関数"""
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        if response.status_code == 200:
            return data.get("articles", [])
        return []
    except Exception:
        return []

def get_latest_news(keyword):
    """
    1. まず「日本語」で探す
    2. 0件なら「全世界（言語指定なし）」で探す
    """
    if not keyword:
        return []

    encoded_keyword = urllib.parse.quote(keyword)

    # --- 作戦1: 日本語の記事を探す ---
    url_ja = f"https://newsapi.org/v2/everything?q={encoded_keyword}&language=ja&sortBy=relevance&pageSize=3&apiKey={NEWS_API_KEY}"
    articles = fetch_from_api(url_ja)
    
    # 日本語の記事が見つかればそれを返す
    valid_articles = [a for a in articles if a.get('title')]
    if valid_articles:
        return valid_articles

    # --- 作戦2: 見つからない場合、全世界から探す（バックアップ） ---
    # テストBで成功した「言語指定なし」の検索を行います
    url_global = f"https://newsapi.org/v2/everything?q={encoded_keyword}&sortBy=relevance&pageSize=3&apiKey={NEWS_API_KEY}"
    articles_global = fetch_from_api(url_global)
    
    valid_global = [a for a in articles_global if a.get('title')]
    
    if valid_global:
        # ユーザーに英語記事になったことを通知したければ、ここでst.toastなどで知らせることも可能
        pass
        
    return valid_global

def summarize_with_gemini(title, content):
    """
    記事が英語でも、日本語で要約させるプロンプト
    """
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        target_text = content if (content and len(content) > 10) else "（本文情報なし）"
        
        prompt = f"""
        あなたはプロのニュース解説者です。
        以下のニュースの「タイトル」と「冒頭文」を読み、その内容を**日本語で**わかりやすく要約してください。
        
        制約:
        - 元の記事が英語などの外国語であっても、必ず**日本語で**出力すること。
        - 3行以内で簡潔にまとめること。
        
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