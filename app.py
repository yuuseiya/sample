import streamlit as st

st.title("AIニュース要約アプリ")
keyword = st.text_input("気になるキーワードを入力してください", "Python")

if st.button("ニュースを取得"):
    st.write(f"{keyword}に関するニュースを検索中...")
    # ここにニュース取得と要約の処理を書いていきます