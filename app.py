import streamlit as st
from database import init_db, save_article, get_all_articles
from news_service import get_latest_news, summarize_with_gemini


import google.generativeai as genai # 追加
# DB初期化
init_db()
st.sidebar.write(f"Gemini Library Version: {genai.__version__}") # これを追記

# アプリのタイトル
st.title("AIニュース要約アプリ 🚀")
keyword = st.text_input("気になるキーワードを入力してください", "Python")

# ニュースを取得
if st.button("ニュースを取得"):
    articles = get_latest_news(keyword)
    
    if not articles:
        st.warning("ニュースが見つかりませんでした。")
    else:
        for article in articles:
            title = article['title']
            url = article['url']
            content = article['description'] or article['content'] # 内容が空の場合の対策
            
            with st.spinner(f'「{title[:20]}...」を要約中...'):
                # 1. Geminiで要約
                summary = summarize_with_gemini(title, content)
                
                # 2. データベースに保存
                save_article(keyword, title, summary, url)
                
                # 3. 画面に表示
                st.markdown(f"### {title}")
                st.info(summary)
                st.write(f"[記事元を見る]({url})")
                st.divider()
        
        st.success("全てのニュースの取得と保存が完了しました！")

# 最近の要約履歴
st.write("---") # 区切り線
st.header("最近の要約履歴 📚")

# データベースから全データを取得
history = get_all_articles()

if not history:
    st.write("履歴はまだありません。")
else:
    for row in history:
        # データの取り出し（database.pyのSELECT順に対応）
        h_keyword, h_title, h_summary, h_url = row
        
        # 折りたたみパネルで表示
        with st.expander(f"[{h_keyword}] {h_title}"):
            st.info(h_summary)
            st.write(f"[元の記事を見る]({h_url})")