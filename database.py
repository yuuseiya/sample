import sqlite3

def init_db():
    conn = sqlite3.connect('news_data.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS articles
                 (title TEXT, summary TEXT, url TEXT)''')
    conn.commit()
    conn.close()

def save_article(title, summary, url):
    conn = sqlite3.connect('news_data.db')
    c = conn.cursor()
    c.execute('INSERT INTO articles (title, summary, url) VALUES (?, ?, ?)', (title, summary, url))
    conn.commit()
    conn.close()
    