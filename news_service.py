import requests
import streamlit as st
import urllib.parse

# ---------------------------------------------------------
GEMINI_API_KEY = "AIzaSyD3d2BeshRCGJ5ViyRwQ-8HU1aa3RUpvos"
NEWS_API_KEY = "91f56cb2fffc414582ff4d22970981d9"
# ---------------------------------------------------------
# 例: DIRECT_API_KEY = "a1b2c3d4e5..." 
DIRECT_API_KEY = ""  # ←ここにキーを貼る（引用符 " " を忘れずに）

def get_api_key():
    # 直接貼り付けがあればそれを優先、なければsecretsを見る
    if DIRECT_API_KEY:
        return DIRECT_API_KEY
    try:
        return st.secrets["NEWS_API_KEY"]
    except:
        return None

def get_latest_news(keyword):
    api_key = get_api_key()
    
    # 1. APIキーがない場合
    if not api_key:
        st.error("❌ APIキーが見つかりません。news_service.py の DIRECT_API_KEY に直接貼ってテストしてください。")
        return []

    if not keyword:
        return []

    # 2. URLの構築（日本語対応）
    encoded_keyword = urllib.parse.quote(keyword)
    # 取得条件を緩める（language制限を一旦外す、sortをrelevanceにする）
    url = f"https://newsapi.org/v2/everything?q={encoded_keyword}&sortBy=relevance&pageSize=3&apiKey={api_key}"
    
    try:
        # 3. 接続テスト
        st.markdown(f"**📡 接続中...** (検索語: {keyword})")
        response = requests.get(url)
        data = response.json()
        
        # 4. 【重要】APIからの生のエラーメッセージを表示
        if response.status_code != 200:
            st.error(f"❌ 通信エラー (Status: {response.status_code})")
            st.code(data, language='json') # エラー内容を詳細表示
            return []
            
        # 5. 結果が0件の場合
        articles = data.get("articles", [])
        if not articles:
            st.warning("⚠️ ニュースが見つかりませんでした (ヒット数: 0)")
            st.json(data) # どんなレスポンスだったか表示
            return []

        # 6. 成功した場合
        st.success(f"✅ {len(articles)} 件取得成功！")
        return [a for a in articles if a.get('title')]

    except Exception as e:
        st.error(f"❌ 予期せぬエラー: {e}")
        return []

# Gemini要約は一旦ダミーにして、ニュース取得のエラー切り分けに集中します
def summarize_with_gemini(title, content):
    return "【テスト中】要約機能は一時的に停止しています。"