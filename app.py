import streamlit as st
from database import init_db, save_article, get_all_articles
from news_service import get_latest_news, summarize_with_gemini

st.set_page_config(page_title="AIニュース要約", page_icon="🚀")

# DB初期化
init_db()

st.title("AIニュース要約アプリ 🚀")
keyword = st.text_input("キーワードを入力（例: AI, トヨタ, 大谷翔平）", "AI")

if st.button("ニュースを取得"):
    if not keyword:
        st.warning("キーワードを入れてください")
    else:
        # ニュース取得（生きているAPIエンドポイントを使用）
        articles = get_latest_news(keyword)
        
        if not articles:
            st.warning("そのキーワードでは記事が見つかりませんでした。別の言葉（例：Python, 日本）で試してください。")
        else:
            # プログレスバー
            progress_text = "ニュースを読んでいます..."
            my_bar = st.progress(0, text=progress_text)
            total = len(articles)

            for i, article in enumerate(articles):
                title = article['title']
                url = article['url']
                content = article.get('description') or article.get('content') or ""
                
                # Gemini要約
                summary = summarize_with_gemini(title, content)
                
                # 保存
                save_article(keyword, title, summary, url)
                
                # 表示
                st.markdown(f"### {title}")
                st.info(summary)
                st.write(f"[記事元を見る]({url})")
                st.divider()

                my_bar.progress((i + 1) / total)
            
            my_bar.empty()
            st.success("完了しました！")

# 履歴表示
st.write("---")
st.subheader("📝 保存された履歴")
history = get_all_articles()

if not history:
    st.write("履歴はまだありません。")
else:
    for row in history:
        if len(row) == 4:
            h_keyword, h_title, h_summary, h_url = row
            with st.expander(f"[{h_keyword}] {h_title}"):
                st.write(h_summary)
                st.markdown(f"[リンク]({h_url})")