from db import get_connection


def add_book(title, author, year, isbn, genre, copies):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO books (title, author, year, isbn, genre, copies) VALUES (?, ?, ?, ?, ?, ?)',
        (title, author, year, isbn, genre, copies)
    )
    conn.commit()
    conn.close()


def update_book(book_id, title, author, year, isbn, genre, copies):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE books SET title=?, author=?, year=?, isbn=?, genre=?, copies=? WHERE id=?',
        (title, author, year, isbn, genre, copies, book_id)
    )
    conn.commit()
    conn.close()


def delete_book(book_id):
    conn = get_connection()
    cursor = conn.cursor()
    # Проверка активных выдач
    cursor.execute("SELECT COUNT(*) FROM issues WHERE book_id=? AND status='выдана'", (book_id,))
    if cursor.fetchone()[0] > 0:
        conn.close()
        raise ValueError('Нельзя удалить книгу с активными выдачами')
    cursor.execute('DELETE FROM books WHERE id=?', (book_id,))
    conn.commit()
    conn.close()


def search_books(query):
    conn = get_connection()
    cursor = conn.cursor()
    like = f'%{query}%'
    cursor.execute(
        'SELECT * FROM books WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ? ORDER BY title',
        (like, like, like)
    )
    results = cursor.fetchall()
    conn.close()
    return results


def get_all_books():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM books ORDER BY title')
    results = cursor.fetchall()
    conn.close()
    return results
