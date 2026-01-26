import streamlit as st
import requests

st.title("🚑 ニュース取得 緊急診断モード")

# 1. APIキーの確認
try:
    api_key = st.secrets["NEWS_API_KEY"]
    st.success(f"✅ APIキー読み込み成功: {api_key[:4]}****")
except:
    st.error("❌ secrets.toml から APIキーが読み込めません。")
    st.stop()

# 2. 診断ボタン
if st.button("診断開始"):
    st.write("---")
    
    # 【テストA】トップニュース取得（キーワードなし・最も成功率が高い）
    st.subheader("テストA: 日本のトップニュース (top-headlines)")
    url_a = f"https://newsapi.org/v2/top-headlines?country=jp&pageSize=3&apiKey={api_key}"
    
    try:
        resp_a = requests.get(url_a)
        data_a = resp_a.json()
        
        if resp_a.status_code == 200:
            count = data_a.get("totalResults", 0)
            if count > 0:
                st.success(f"✅ 成功！取得数: {count}件")
                for a in data_a['articles'][:2]:
                    st.write(f"- {a['title']}")
            else:
                st.warning("⚠️ エラーではないが、記事が0件です。")
                st.json(data_a)
        else:
            st.error(f"❌ 失敗 (Status: {resp_a.status_code})")
            st.json(data_a) # エラー内容を表示
            
    except Exception as e:
        st.error(f"通信エラー: {e}")

    st.write("---")

    # 【テストB】キーワード検索 (everything)
    st.subheader("テストB: キーワード検索 'Python' (everything)")
    url_b = f"https://newsapi.org/v2/everything?q=Python&sortBy=publishedAt&pageSize=3&apiKey={api_key}"
    
    try:
        resp_b = requests.get(url_b)
        data_b = resp_b.json()
        
        if resp_b.status_code == 200:
            count = data_b.get("totalResults", 0)
            if count > 0:
                st.success(f"✅ 成功！取得数: {count}件")
            else:
                st.error("❌ 失敗: 記事が0件でした。")
                st.write("考えられる原因: 無料プランの制限で、最新記事がインデックスされていない可能性があります。")
                st.json(data_b)
        else:
            st.error(f"❌ 失敗 (Status: {resp_b.status_code})")
            st.json(data_b)
            
    except Exception as e:
        st.error(f"通信エラー: {e}")