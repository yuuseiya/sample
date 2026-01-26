import streamlit as st
from database import init_db, save_article, get_all_articles
from news_service import get_latest_news, summarize_with_gemini

import streamlit as st

st.write("--- キー読み込みテスト ---")

# NEWS_API_KEY があるか確認
if "NEWS_API_KEY" in st.secrets:
    key = st.secrets["NEWS_API_KEY"]
    # 最初の3文字だけ表示して確認（全部見せると危険なので）
    st.success(f"NEWS_API_KEY を認識しました: {key[:3]}*****")
else:
    st.error("❌ secrets.toml から NEWS_API_KEY が見つかりません！")

st.write("-----------------------")



# ページ設定
st.set_page_config(page_title="AIニュース要約", page_icon="🚀")

# DB初期化（アプリ起動時に必ず実行）
init_db()

# アプリのタイトル
st.title("AIニュース要約アプリ 🚀")
keyword = st.text_input("気になるキーワードを入力してください", "Python")

# ニュースを取得ボタン
if st.button("ニュースを取得"):
    if not keyword:
        st.warning("キーワードを入力してください。")
    else:
        articles = get_latest_news(keyword)
        
        if not articles:
            st.warning("ニュースが見つかりませんでした。別のキーワードを試してください。")
        else:
            # プログレスバー（進行状況）の表示
            progress_text = "ニュースを要約中..."
            my_bar = st.progress(0, text=progress_text)
            total_articles = len(articles)

            for i, article in enumerate(articles):
                title = article['title']
                url = article['url']
                # descriptionがNoneの場合はcontentを使う、両方なければ空文字
                content = article.get('description') or article.get('content') or ""
                
                # Geminiで要約
                summary = summarize_with_gemini(title, content)
                
                # データベースに保存
                save_article(keyword, title, summary, url)
                
                # 画面に表示
                st.markdown(f"### {title}")
                st.info(summary)
                st.write(f"[記事元を見る]({url})")
                st.divider()

                # プログレスバー更新
                my_bar.progress((i + 1) / total_articles, text=f"{i+1}/{total_articles} 件完了")
            
            my_bar.empty() # バーを消す
            st.success("全てのニュースの取得と保存が完了しました！")

# --- 履歴セクション ---
st.write("---")
st.header("最近の要約履歴 📚")

history = get_all_articles()

if not history:
    st.write("履歴はまだありません。")
else:
    for row in history:
        # 列数が合わない場合のエラー回避
        if len(row) == 4:
            h_keyword, h_title, h_summary, h_url = row
            
            with st.expander(f"[{h_keyword}] {h_title}"):
                st.write(h_summary)
                st.markdown(f"[元の記事を見る]({h_url})")