'''


'''

import os
import psycopg2
from flask import Flask, render_template, request, url_for, redirect, jsonify
from rag_agent import ask_agent

app = Flask(__name__)


STREAMLIT_URL = os.environ.get("STREAMLIT_URL", "http://localhost:8501")


def get_db_connection():
    conn = psycopg2.connect(host=os.environ['POSTGRES_HOST'],
                            port = '5432',
                            database=os.environ['POSTGRES_DB'],
                            user=os.environ['POSTGRES_USER'],
                            password=os.environ['POSTGRES_PASSWORD'])
    return conn



@app.route('/')
def index():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM books;')
    books = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('index.html', books=books)


@app.route('/create/', methods=('GET', 'POST'))
def create():
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        pages_num = int(request.form['pages_num'])
        review = request.form['review']

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('INSERT INTO books (title, author, pages_num, review)'
                    'VALUES (%s, %s, %s, %s)',
                    (title, author, pages_num, review))
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('index'))

    return render_template('create.html')



@app.route("/rag")
def rag_ui():
    """Redirects users from Flask (/rag) to the Streamlit RAG Agent UI."""
    return redirect(STREAMLIT_URL)


@app.route("/api/rag", methods=["POST"])
def rag_api():
    """Invokes the LangChain RAG agent directly via JSON API."""
    data = request.get_json(silent=True) or {}
    question = data.get("question", "")
    if not question:
        return jsonify({"error": "Missing 'question' field"}), 400
    answer = ask_agent(question)
    return jsonify({"question": question, "answer": answer})



if __name__ == "__main__":
    app.run(host='0.0.0.0', debug=True)

