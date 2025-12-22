import streamlit as st
from database import init_db, save_article

init_db()

st.title("AIニュース要約アプリ")
keyword = st.text_input("気になるキーワードを入力してください", "Python")

if st.button("ニュースを取得"):
    st.write(f"{keyword}に関するニュースを検索中...")
    # ここにニュース取得と要約の処理を書いていきます

    # --- ここに本来はAPI取得の処理が入ります ---
    # 仮のデータで保存の動きをテストしてみます
    temp_title = f"{keyword}の最新情報"
    temp_summary = "これはニュースの要約テストです。"
    temp_url = "https://example.com"
    
    # データベースに保存
    save_article(keyword, temp_title, temp_summary, temp_url)
    
    # 画面に表示
    st.success("ニュースを取得し、データベースに保存しました！")
    st.subheader(temp_title)
    st.write(temp_summary)
    st.write(f"[記事を読む]({temp_url})")