import sqlite3

# データベース名
DB_NAME = 'news_final.db' 

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # urlに UNIQUE を追加して、同じURLの記事が重複して保存されないように設定
    c.execute('''CREATE TABLE IF NOT EXISTS articles
                 (keyword TEXT, title TEXT, summary TEXT, url TEXT UNIQUE)''')
    conn.commit()
    conn.close()

def save_article(keyword, title, summary, url):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # INSERT OR IGNORE: すでに同じURLがあれば保存せず無視する（エラーにならない）
    c.execute('INSERT OR IGNORE INTO articles (keyword, title, summary, url) VALUES (?, ?, ?, ?)', 
              (keyword, title, summary, url))
    conn.commit()
    conn.close()

def get_all_articles():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # 最新順（rowid DESC）で取得
    c.execute('SELECT keyword, title, summary, url FROM articles ORDER BY rowid DESC')
    rows = c.fetchall()
    conn.close()
    return rows