from db import get_connection


def add_reader(full_name, birth_date, ticket_number, phone, email):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO readers (full_name, birth_date, ticket_number, phone, email) VALUES (?, ?, ?, ?, ?)',
        (full_name, birth_date, ticket_number, phone, email)
    )
    conn.commit()
    conn.close()


def update_reader(reader_id, full_name, birth_date, ticket_number, phone, email):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE readers SET full_name=?, birth_date=?, ticket_number=?, phone=?, email=? WHERE id=?',
        (full_name, birth_date, ticket_number, phone, email, reader_id)
    )
    conn.commit()
    conn.close()


def delete_reader(reader_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM issues WHERE reader_id=? AND status='выдана'", (reader_id,))
    if cursor.fetchone()[0] > 0:
        conn.close()
        raise ValueError('Нельзя удалить читателя с активными выдачами')
    cursor.execute('DELETE FROM readers WHERE id=?', (reader_id,))
    conn.commit()
    conn.close()


def search_readers(query):
    conn = get_connection()
    cursor = conn.cursor()
    like = f'%{query}%'
    cursor.execute(
        'SELECT * FROM readers WHERE full_name LIKE ? OR ticket_number LIKE ? ORDER BY full_name',
        (like, like)
    )
    results = cursor.fetchall()
    conn.close()
    return results


def get_all_readers():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM readers ORDER BY full_name')
    results = cursor.fetchall()
    conn.close()
    return results
