import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta

import books as bk
import readers as rd
import issues as iss


# ─── helpers ───────────────────────────────────────────────────────────────────

def clear_frame(frame):
    for w in frame.winfo_children():
        w.destroy()


def row_label(parent, text, row, col=0, **kw):
    tk.Label(parent, text=text, anchor='w', **kw).grid(
        row=row, column=col, sticky='w', padx=6, pady=3)


def row_entry(parent, row, col=1, width=30):
    e = tk.Entry(parent, width=width)
    e.grid(row=row, column=col, sticky='ew', padx=6, pady=3)
    return e


def build_tree(parent, columns, headings, widths, height=16):
    frame = tk.Frame(parent)
    sb = ttk.Scrollbar(frame, orient='vertical')
    tree = ttk.Treeview(frame, columns=columns, show='headings',
                        height=height, yscrollcommand=sb.set)
    sb.config(command=tree.yview)
    for col, head, w in zip(columns, headings, widths):
        tree.heading(col, text=head)
        tree.column(col, width=w, minwidth=40)
    tree.pack(side='left', fill='both', expand=True)
    sb.pack(side='right', fill='y')
    return frame, tree


# ─── BOOKS TAB ─────────────────────────────────────────────────────────────────

def make_books_tab(nb):
    tab = ttk.Frame(nb)
    nb.add(tab, text='Книги')

    # ── search bar ──
    top = tk.Frame(tab)
    top.pack(fill='x', padx=8, pady=6)
    tk.Label(top, text='Поиск:').pack(side='left')
    search_var = tk.StringVar()
    tk.Entry(top, textvariable=search_var, width=30).pack(side='left', padx=4)
    tk.Button(top, text='Найти', command=lambda: refresh()).pack(side='left', padx=2)
    tk.Button(top, text='Сбросить', command=lambda: [search_var.set(''), refresh()]).pack(side='left')

    # ── table ──
    cols = ('id', 'title', 'author', 'year', 'isbn', 'genre', 'copies')
    heads = ('ID', 'Название', 'Автор', 'Год', 'ISBN', 'Жанр', 'Экз.')
    widths = (40, 220, 160, 50, 110, 100, 40)
    tree_frame, tree = build_tree(tab, cols, heads, widths)
    tree_frame.pack(fill='both', expand=True, padx=8)

    def refresh():
        q = search_var.get().strip()
        rows = bk.search_books(q) if q else bk.get_all_books()
        tree.delete(*tree.get_children())
        for r in rows:
            tree.insert('', 'end', values=(r['id'], r['title'], r['author'],
                                           r['year'] or '', r['isbn'] or '',
                                           r['genre'] or '', r['copies']))

    refresh()

    # ── form ──
    form = tk.LabelFrame(tab, text='Данные книги', padx=6, pady=6)
    form.pack(fill='x', padx=8, pady=6)
    for i, lbl in enumerate(['Название *', 'Автор *', 'Год', 'ISBN', 'Жанр', 'Экземпляры *']):
        row_label(form, lbl, i)
    e_title  = row_entry(form, 0)
    e_author = row_entry(form, 1)
    e_year   = row_entry(form, 2, width=10)
    e_isbn   = row_entry(form, 3, width=15)
    e_genre  = row_entry(form, 4)
    e_copies = row_entry(form, 5, width=6)
    e_copies.insert(0, '1')

    def fill_form(event=None):
        sel = tree.selection()
        if not sel:
            return
        vals = tree.item(sel[0])['values']
        for e, v in zip([e_title, e_author, e_year, e_isbn, e_genre, e_copies],
                        [vals[1], vals[2], vals[3], vals[4], vals[5], vals[6]]):
            e.delete(0, 'end')
            e.insert(0, str(v) if v else '')

    tree.bind('<<TreeviewSelect>>', fill_form)

    def get_fields():
        title  = e_title.get().strip()
        author = e_author.get().strip()
        if not title or not author:
            raise ValueError('Название и автор обязательны')
        year   = int(e_year.get()) if e_year.get().strip() else None
        isbn   = e_isbn.get().strip() or None
        genre  = e_genre.get().strip() or None
        copies = int(e_copies.get()) if e_copies.get().strip() else 1
        return title, author, year, isbn, genre, copies

    def clear_form():
        for e in [e_title, e_author, e_year, e_isbn, e_genre]:
            e.delete(0, 'end')
        e_copies.delete(0, 'end')
        e_copies.insert(0, '1')

    def on_add():
        try:
            bk.add_book(*get_fields())
            refresh()
            clear_form()
        except Exception as ex:
            messagebox.showerror('Ошибка', str(ex))

    def on_update():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning('Внимание', 'Выберите книгу')
            return
        book_id = tree.item(sel[0])['values'][0]
        try:
            bk.update_book(book_id, *get_fields())
            refresh()
        except Exception as ex:
            messagebox.showerror('Ошибка', str(ex))

    def on_delete():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning('Внимание', 'Выберите книгу')
            return
        book_id = tree.item(sel[0])['values'][0]
        if not messagebox.askyesno('Подтверждение', 'Удалить книгу?'):
            return
        try:
            bk.delete_book(book_id)
            refresh()
            clear_form()
        except Exception as ex:
            messagebox.showerror('Ошибка', str(ex))

    btns = tk.Frame(form)
    btns.grid(row=6, column=0, columnspan=2, pady=6)
    tk.Button(btns, text='Добавить',     width=12, command=on_add).pack(side='left', padx=4)
    tk.Button(btns, text='Сохранить',    width=12, command=on_update).pack(side='left', padx=4)
    tk.Button(btns, text='Удалить',      width=12, command=on_delete).pack(side='left', padx=4)
    tk.Button(btns, text='Очистить',     width=12, command=clear_form).pack(side='left', padx=4)


# ─── READERS TAB ───────────────────────────────────────────────────────────────

def make_readers_tab(nb):
    tab = ttk.Frame(nb)
    nb.add(tab, text='Читатели')

    top = tk.Frame(tab)
    top.pack(fill='x', padx=8, pady=6)
    tk.Label(top, text='Поиск:').pack(side='left')
    search_var = tk.StringVar()
    tk.Entry(top, textvariable=search_var, width=30).pack(side='left', padx=4)
    tk.Button(top, text='Найти',   command=lambda: refresh()).pack(side='left', padx=2)
    tk.Button(top, text='Сбросить', command=lambda: [search_var.set(''), refresh()]).pack(side='left')

    cols  = ('id', 'full_name', 'birth_date', 'ticket_number', 'phone', 'email')
    heads = ('ID', 'ФИО', 'Дата рождения', 'Номер билета', 'Телефон', 'E-mail')
    widths = (40, 200, 100, 110, 120, 150)
    tree_frame, tree = build_tree(tab, cols, heads, widths)
    tree_frame.pack(fill='both', expand=True, padx=8)

    def refresh():
        q = search_var.get().strip()
        rows = rd.search_readers(q) if q else rd.get_all_readers()
        tree.delete(*tree.get_children())
        for r in rows:
            tree.insert('', 'end', values=(r['id'], r['full_name'],
                                           r['birth_date'] or '', r['ticket_number'] or '',
                                           r['phone'] or '', r['email'] or ''))
    refresh()

    form = tk.LabelFrame(tab, text='Данные читателя', padx=6, pady=6)
    form.pack(fill='x', padx=8, pady=6)
    for i, lbl in enumerate(['ФИО *', 'Дата рождения', 'Номер билета', 'Телефон', 'E-mail']):
        row_label(form, lbl, i)
    e_name   = row_entry(form, 0)
    e_bdate  = row_entry(form, 1, width=12)
    e_ticket = row_entry(form, 2, width=14)
    e_phone  = row_entry(form, 3, width=16)
    e_email  = row_entry(form, 4)

    def fill_form(event=None):
        sel = tree.selection()
        if not sel:
            return
        v = tree.item(sel[0])['values']
        for e, val in zip([e_name, e_bdate, e_ticket, e_phone, e_email],
                          [v[1], v[2], v[3], v[4], v[5]]):
            e.delete(0, 'end')
            e.insert(0, str(val) if val else '')

    tree.bind('<<TreeviewSelect>>', fill_form)

    def get_fields():
        name = e_name.get().strip()
        if not name:
            raise ValueError('ФИО обязательно')
        return (name, e_bdate.get().strip() or None,
                e_ticket.get().strip() or None,
                e_phone.get().strip() or None,
                e_email.get().strip() or None)

    def clear_form():
        for e in [e_name, e_bdate, e_ticket, e_phone, e_email]:
            e.delete(0, 'end')

    def on_add():
        try:
            rd.add_reader(*get_fields())
            refresh(); clear_form()
        except Exception as ex:
            messagebox.showerror('Ошибка', str(ex))

    def on_update():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning('Внимание', 'Выберите читателя'); return
        rid = tree.item(sel[0])['values'][0]
        try:
            rd.update_reader(rid, *get_fields())
            refresh()
        except Exception as ex:
            messagebox.showerror('Ошибка', str(ex))

    def on_delete():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning('Внимание', 'Выберите читателя'); return
        rid = tree.item(sel[0])['values'][0]
        if not messagebox.askyesno('Подтверждение', 'Удалить читателя?'):
            return
        try:
            rd.delete_reader(rid)
            refresh(); clear_form()
        except Exception as ex:
            messagebox.showerror('Ошибка', str(ex))

    btns = tk.Frame(form)
    btns.grid(row=5, column=0, columnspan=2, pady=6)
    tk.Button(btns, text='Добавить',  width=12, command=on_add).pack(side='left', padx=4)
    tk.Button(btns, text='Сохранить', width=12, command=on_update).pack(side='left', padx=4)
    tk.Button(btns, text='Удалить',   width=12, command=on_delete).pack(side='left', padx=4)
    tk.Button(btns, text='Очистить',  width=12, command=clear_form).pack(side='left', padx=4)


# ─── ISSUES TAB ────────────────────────────────────────────────────────────────

def make_issues_tab(nb):
    tab = ttk.Frame(nb)
    nb.add(tab, text='Выдачи')

    # ── active issues ──
    tk.Label(tab, text='Активные выдачи', font=('', 10, 'bold')).pack(anchor='w', padx=8, pady=(8, 2))
    cols  = ('id', 'title', 'reader', 'issue_date', 'due_date')
    heads = ('ID', 'Книга', 'Читатель', 'Дата выдачи', 'Срок возврата')
    widths = (40, 220, 180, 100, 100)
    tree_frame, tree = build_tree(tab, cols, heads, widths, height=10)
    tree_frame.pack(fill='both', expand=True, padx=8)

    today = date.today().isoformat()

    def refresh():
        rows = iss.get_active_issues()
        tree.delete(*tree.get_children())
        for r in rows:
            tag = 'overdue' if r['due_date'] < today else ''
            tree.insert('', 'end', values=(r['id'], r['title'], r['full_name'],
                                           r['issue_date'], r['due_date']), tags=(tag,))
        tree.tag_configure('overdue', background='#ffcccc')

    refresh()

    def on_return():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning('Внимание', 'Выберите выдачу'); return
        issue_id = tree.item(sel[0])['values'][0]
        try:
            iss.return_book(issue_id)
            messagebox.showinfo('Готово', 'Возврат зарегистрирован')
            refresh()
        except Exception as ex:
            messagebox.showerror('Ошибка', str(ex))

    tk.Button(tab, text='Зарегистрировать возврат', command=on_return).pack(pady=4)

    # ── new issue form ──
    form = tk.LabelFrame(tab, text='Новая выдача', padx=6, pady=6)
    form.pack(fill='x', padx=8, pady=4)

    row_label(form, 'Книга *', 0)
    row_label(form, 'Читатель *', 1)
    row_label(form, 'Срок возврата *', 2)

    book_var   = tk.StringVar()
    reader_var = tk.StringVar()

    book_cb   = ttk.Combobox(form, textvariable=book_var,   width=40, state='readonly')
    reader_cb = ttk.Combobox(form, textvariable=reader_var, width=40, state='readonly')
    book_cb.grid(row=0, column=1, sticky='ew', padx=6, pady=3)
    reader_cb.grid(row=1, column=1, sticky='ew', padx=6, pady=3)

    e_due = row_entry(form, 2, width=12)
    default_due = (date.today() + timedelta(days=14)).isoformat()
    e_due.insert(0, default_due)

    # book/reader id maps
    book_map   = {}
    reader_map = {}

    def load_combos():
        all_books = bk.get_all_books()
        all_readers = rd.get_all_readers()
        book_map.clear(); reader_map.clear()
        b_labels = []
        for b in all_books:
            label = f"{b['title']} — {b['author']} (экз: {b['copies']})"
            book_map[label] = b['id']
            b_labels.append(label)
        r_labels = []
        for r in all_readers:
            label = f"{r['full_name']} [{r['ticket_number'] or '—'}]"
            reader_map[label] = r['id']
            r_labels.append(label)
        book_cb['values']   = b_labels
        reader_cb['values'] = r_labels

    load_combos()

    def on_issue():
        b_label = book_var.get()
        r_label = reader_var.get()
        due     = e_due.get().strip()
        if not b_label or not r_label or not due:
            messagebox.showwarning('Внимание', 'Заполните все поля'); return
        try:
            iss.add_issue(book_map[b_label], reader_map[r_label], due)
            messagebox.showinfo('Готово', 'Выдача зарегистрирована')
            load_combos()
            refresh()
        except Exception as ex:
            messagebox.showerror('Ошибка', str(ex))

    btns = tk.Frame(form)
    btns.grid(row=3, column=0, columnspan=2, pady=6)
    tk.Button(btns, text='Выдать книгу',     width=16, command=on_issue).pack(side='left', padx=4)
    tk.Button(btns, text='Обновить списки',  width=16, command=load_combos).pack(side='left', padx=4)


# ─── OVERDUE TAB ───────────────────────────────────────────────────────────────

def make_overdue_tab(nb):
    tab = ttk.Frame(nb)
    nb.add(tab, text='Задолженники')

    cols  = ('id', 'title', 'reader', 'phone', 'issue_date', 'due_date')
    heads = ('ID', 'Книга', 'Читатель', 'Телефон', 'Выдана', 'Срок')
    widths = (40, 200, 160, 120, 100, 100)
    tree_frame, tree = build_tree(tab, cols, heads, widths)
    tree_frame.pack(fill='both', expand=True, padx=8, pady=8)

    def refresh():
        rows = iss.get_overdue_issues()
        tree.delete(*tree.get_children())
        for r in rows:
            tree.insert('', 'end', values=(r['id'], r['title'], r['full_name'],
                                           r['phone'] or '—', r['issue_date'], r['due_date']))

    refresh()
    tk.Button(tab, text='Обновить', command=refresh).pack(pady=4)


# ─── MAIN WINDOW ───────────────────────────────────────────────────────────────

def run_app():
    root = tk.Tk()
    root.title('Библиотека — учёт книг и читателей')
    root.geometry('900x680')
    root.resizable(True, True)

    nb = ttk.Notebook(root)
    nb.pack(fill='both', expand=True, padx=6, pady=6)

    make_books_tab(nb)
    make_readers_tab(nb)
    make_issues_tab(nb)
    make_overdue_tab(nb)

    root.mainloop()
