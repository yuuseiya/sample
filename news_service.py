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

# -------------------------------------------------------
# 【新機能】使えるモデルを自動で探す関数
# -------------------------------------------------------
def get_working_model():
    """
    ユーザーの環境で実際に使えるモデル名（gemini-pro等）を
    APIに問い合わせて自動取得する。
    """
    try:
        # APIに「使えるモデル一覧」を問い合わせる
        for m in genai.list_models():
            # "generateContent"（文章生成）に対応しているモデルを探す
            if 'generateContent' in m.supported_generation_methods:
                name = m.name
                # "flash" か "pro" がつく最新モデルを優先的に採用
                if 'flash' in name or 'pro' in name:
                    return name
        
        # もし見つからなければ基本のモデル名を返す
        return 'models/gemini-pro'
    except Exception:
        # リスト取得さえ失敗した場合は最後の手段
        return 'gemini-pro'

# 起動時に一度だけモデル名を決定しておく
USED_MODEL_NAME = get_working_model()
# -------------------------------------------------------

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
    1. 日本語で探す
    2. なければ全世界から探す
    """
    if not keyword:
        return []

    encoded_keyword = urllib.parse.quote(keyword)

    # 作戦1: 日本語記事
    url_ja = f"https://newsapi.org/v2/everything?q={encoded_keyword}&language=ja&sortBy=relevance&pageSize=3&apiKey={NEWS_API_KEY}"
    articles = fetch_from_api(url_ja)
    
    valid_articles = [a for a in articles if a.get('title')]
    if valid_articles:
        return valid_articles

    # 作戦2: バックアップ（全世界）
    url_global = f"https://newsapi.org/v2/everything?q={encoded_keyword}&sortBy=relevance&pageSize=3&apiKey={NEWS_API_KEY}"
    articles_global = fetch_from_api(url_global)
    
    return [a for a in articles_global if a.get('title')]

def summarize_with_gemini(title, content):
    """
    自動検出したモデルを使って要約する
    """
    try:
        # ここで、さっき自動で見つけたモデル名を使う
        model = genai.GenerativeModel(USED_MODEL_NAME)
        
        target_text = content if (content and len(content) > 10) else "（本文情報なし）"
        
        prompt = f"""
        あなたはプロのニュース解説者です。
        以下のニュースの「タイトル」と「冒頭文」を読み、その内容を**日本語で**わかりやすく要約してください。
        
        制約:
        - 3行以内で簡潔にまとめること。
        - 元が英語でも必ず日本語に翻訳して出力すること。
        
        【タイトル】: {title}
        【冒頭文】: {target_text}
        """
        
        response = model.generate_content(prompt)
        
        if response.candidates and response.candidates[0].content.parts:
            return response.text
        else:
            return "※ AIの安全基準により要約できませんでした。"

    except Exception as e:
        # 万が一エラーが出たら、モデル名も一緒に表示して原因をわかりやすくする
        return f"要約エラー (モデル: {USED_MODEL_NAME}): {str(e)}"