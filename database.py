import sqlite3

# データベース名を一新
DB_NAME = 'news_final.db' 

#データベースの初期設定
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS articles
                 (keyword TEXT, title TEXT, summary TEXT, url TEXT)''')
    conn.commit()
    conn.close()

# データベースに保存
def save_article(keyword, title, summary, url):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # 4つのデータ（?が4つ）を保存するようにします
    c.execute('INSERT INTO articles (keyword, title, summary, url) VALUES (?, ?, ?, ?)', 
              (keyword, title, summary, url))
    conn.commit()
    conn.close()

# データベースから全てのデータを取り出す
def get_all_articles():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # 保存されている4つの列を取り出します
    c.execute('SELECT keyword, title, summary, url FROM articles ORDER BY rowid DESC')
    rows = c.fetchall()
    conn.close()
    return rows