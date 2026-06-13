from db import get_connection
from datetime import date


def add_issue(book_id, reader_id, due_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT copies FROM books WHERE id=?', (book_id,))
    row = cursor.fetchone()
    if not row or row['copies'] < 1:
        conn.close()
        raise ValueError('Нет доступных экземпляров')
    issue_date = date.today().isoformat()
    cursor.execute(
        'INSERT INTO issues (book_id, reader_id, issue_date, due_date, status) VALUES (?, ?, ?, ?, ?)',
        (book_id, reader_id, issue_date, due_date, 'выдана')
    )
    cursor.execute('UPDATE books SET copies = copies - 1 WHERE id=?', (book_id,))
    conn.commit()
    conn.close()


def return_book(issue_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT book_id FROM issues WHERE id=?', (issue_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise ValueError('Выдача не найдена')
    return_date = date.today().isoformat()
    cursor.execute(
        'UPDATE issues SET return_date=?, status=? WHERE id=?',
        (return_date, 'возвращена', issue_id)
    )
    cursor.execute('UPDATE books SET copies = copies + 1 WHERE id=?', (row['book_id'],))
    conn.commit()
    conn.close()


def get_active_issues():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT i.id, b.title, r.full_name, i.issue_date, i.due_date
        FROM issues i
        JOIN books b ON b.id = i.book_id
        JOIN readers r ON r.id = i.reader_id
        WHERE i.status = 'выдана'
        ORDER BY i.due_date
    ''')
    results = cursor.fetchall()
    conn.close()
    return results


def get_overdue_issues():
    conn = get_connection()
    cursor = conn.cursor()
    today = date.today().isoformat()
    cursor.execute('''
        SELECT i.id, b.title, r.full_name, r.phone, i.issue_date, i.due_date
        FROM issues i
        JOIN books b ON b.id = i.book_id
        JOIN readers r ON r.id = i.reader_id
        WHERE i.status = 'выдана' AND i.due_date < ?
        ORDER BY i.due_date
    ''', (today,))
    results = cursor.fetchall()
    conn.close()
    return results
