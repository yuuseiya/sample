import sqlite3

#データベースの初期設定
def init_db():
    conn = sqlite3.connect('news_data2.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS articles
                 (title TEXT, summary TEXT, url TEXT)''')
    conn.commit()
    conn.close()

#データを保存する
def save_article(title, summary, url):
    conn = sqlite3.connect('news_data2.db')
    c = conn.cursor()
    c.execute('INSERT INTO articles (title, summary, url) VALUES (?, ?, ?)', (title, summary, url))
    conn.commit()
    conn.close()

#保存されているデータを新しい順（最後に追加したものが一番上）に取得する関数
def get_all_articles():
    """保存されたニュースをすべて取得する（新しい順）"""
    conn = sqlite3.connect('news_data2.db')
    c = conn.cursor()
    # rowidの降順（DESC）で取得することで、新しい順になります
    c.execute('SELECT keyword, title, summary, url FROM articles ORDER BY rowid DESC')
    rows = c.fetchall()
    conn.close()
    return rows
