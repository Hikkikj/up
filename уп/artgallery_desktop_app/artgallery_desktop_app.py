"""
ArtGallery Desktop Application (Python, PyQt5) — добавлено поле цены у картин и необязательное изображение

Изменения в этой версии:
- В таблицу `paintings` добавлено поле `price` (REAL). Если база уже существует, поле добавляется автоматически.
- В интерфейс добавлено поле "Цена" (обязательное при создании/редактировании картины). Значение должно быть больше 0.
- Изображение у картины теперь необязательно: можно не загружать файл, тогда картина сохраняется без изображения; при наличии изображения — оно отображается в диалоге просмотра.
- В таблице картин добавлен столбец "Цена".
- Остальной функционал сохранён.

Запуск: как раньше (PyQt5, Pillow).
"""

import sys
import os
import sqlite3
from datetime import datetime
from PyQt5 import QtWidgets, QtGui, QtCore
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QLineEdit, QTextEdit,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QHBoxLayout, QFileDialog,
    QMessageBox, QTabWidget, QComboBox, QSpinBox, QDateEdit, QDoubleSpinBox
)
from PIL import Image

DB_PATH = 'artgallery.db'
IMAGES_DIR = 'images'

# ---------- Database helper (с миграцией для price) ----------
class DB:
    def __init__(self, path=DB_PATH):
        self.path = path
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.ensure_schema()
        self.ensure_migrations()

    def ensure_schema(self):
        cur = self.conn.cursor()
        cur.executescript('''
        CREATE TABLE IF NOT EXISTS artists (
            artist_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            bio TEXT
        );
        CREATE TABLE IF NOT EXISTS exhibitions (
            exhibition_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            start_date TEXT,
            end_date TEXT,
            location TEXT
        );
        CREATE TABLE IF NOT EXISTS paintings (
            painting_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            image TEXT,
            artist_id INTEGER,
            exhibition_id INTEGER,
            status TEXT,
            price REAL
        );
        CREATE TABLE IF NOT EXISTS sales (
            sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
            painting_id INTEGER,
            buyer_name TEXT,
            sale_date TEXT,
            sold_price REAL,
            seller_id INTEGER
        );
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT,
            role TEXT,
            full_name TEXT
        );
        ''')
        self.conn.commit()

    def ensure_migrations(self):
        # если в существующей таблице paintings нет столбца price, добавим его
        cur = self.conn.cursor()
        cur.execute("PRAGMA table_info(paintings)")
        cols = [r[1] for r in cur.fetchall()]
        if 'price' not in cols:
            try:
                cur.execute('ALTER TABLE paintings ADD COLUMN price REAL')
                self.conn.commit()
            except Exception as e:
                print('Migration error (adding price):', e)

    def query(self, sql, params=()):
        cur = self.conn.cursor()
        cur.execute(sql, params)
        return cur

    def fetchall(self, sql, params=()):
        cur = self.query(sql, params)
        return cur.fetchall()

    def fetchone(self, sql, params=()):
        cur = self.query(sql, params)
        return cur.fetchone()

    def execute(self, sql, params=()):
        cur = self.conn.cursor()
        cur.execute(sql, params)
        self.conn.commit()
        return cur.lastrowid

# ---------- Utilities ----------

def ensure_images_dir():
    if not os.path.exists(IMAGES_DIR):
        os.makedirs(IMAGES_DIR)


def save_image(src_path):
    ensure_images_dir()
    if not src_path:
        return None
    try:
        ext = os.path.splitext(src_path)[1].lower()
        name = f"img_{int(datetime.now().timestamp())}{ext}"
        dst = os.path.join(IMAGES_DIR, name)
        # уменьшить изображение
        img = Image.open(src_path)
        img.thumbnail((1000, 1000))
        img.save(dst)
        return dst
    except Exception as e:
        print('save_image error', e)
        return None

# ---------- Стиль (без изменений) ----------
APP_STYLE = """
QWidget { font-family: 'Segoe UI', 'Arial', sans-serif; font-size: 12px; }
QMainWindow { background: #f6f7fb; }
QTabWidget::pane { border: 0; }
QTabBar::tab { background: #ffffff; border: 1px solid #e3e6ef; padding: 8px 16px; margin: 2px; border-radius: 6px; }
QTabBar::tab:selected { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #eef2ff, stop:1 #ffffff); }
QPushButton { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #6c8cff, stop:1 #5a73e6); color: white; padding: 6px 12px; border-radius: 6px; border: none; }
QPushButton:hover { background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #5a73e6, stop:1 #4660c9); }
QPushButton[flat="true"] { background: transparent; color: #333; }
QLineEdit, QTextEdit, QComboBox, QSpinBox, QDateEdit, QDoubleSpinBox { background: #ffffff; border: 1px solid #e3e6ef; padding: 6px; border-radius: 6px; }
QTableWidget { background: #ffffff; gridline-color: #efeff6; }
QHeaderView::section { background: #fafbff; padding: 6px; border: 0; }
QTableWidget::item { padding: 8px; }
QLabel.header { font-weight: 600; font-size: 16px; margin: 6px 0; }
"""

# ---------- Основное окно и табы (упрощённо, русские подписи) ----------
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, db: DB):
        super().__init__()
        self.db = db
        self.setWindowTitle('ArtGallery — Десктоп')
        self.resize(1100, 720)
        self.setStyleSheet(APP_STYLE)

        central = QtWidgets.QWidget()
        v = QVBoxLayout()
        central.setLayout(v)

        header = QLabel('Панель управления галереей')
        header.setStyleSheet('font-size:20px; font-weight:700; padding:10px 6px;')
        v.addWidget(header)

        tabs = QTabWidget()
        tabs.addTab(ArtistsTab(self.db), 'Художники')
        tabs.addTab(PaintingsTab(self.db), 'Картины')
        tabs.addTab(ExhibitionsTab(self.db), 'Выставки')
        tabs.addTab(SalesTab(self.db), 'Продажи')
        tabs.addTab(UsersTab(self.db), 'Пользователи')

        v.addWidget(tabs)
        self.setCentralWidget(central)

# ---------- Вспомогательная панель кнопок ----------
class ToolPanel(QWidget):
    def __init__(self, parent=None, add_text='Добавить', edit_text='Редактировать', del_text='Удалить', extra_buttons=None):
        super().__init__(parent)
        h = QHBoxLayout()
        h.setContentsMargins(0, 6, 0, 6)
        self.setLayout(h)
        self.add_btn = QPushButton(add_text)
        self.edit_btn = QPushButton(edit_text)
        self.del_btn = QPushButton(del_text)
        self.refresh_btn = QPushButton('Обновить')
        self.refresh_btn.setProperty('flat', True)
        self.refresh_btn.setStyleSheet('color:#4b4f60;')
        h.addWidget(self.add_btn)
        h.addWidget(self.edit_btn)
        h.addWidget(self.del_btn)
        if extra_buttons:
            for b in extra_buttons:
                h.addWidget(b)
        h.addStretch()
        h.addWidget(self.refresh_btn)

# ---------- Художники (как прежде) ----------
class ArtistsTab(QWidget):
    def __init__(self, db: DB):
        super().__init__(); self.db = db
        l = QVBoxLayout(); self.setLayout(l)
        self.table = QTableWidget(); self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(['ID', 'Имя', 'Биография'])
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        l.addWidget(self.table)
        tools = ToolPanel(self, add_text='Добавить художника', edit_text='Редактировать', del_text='Удалить')
        l.addWidget(tools)
        tools.add_btn.clicked.connect(self.add_artist)
        tools.edit_btn.clicked.connect(self.edit_artist)
        tools.del_btn.clicked.connect(self.delete_artist)
        tools.refresh_btn.clicked.connect(self.load_data)
        self.load_data()

    def load_data(self):
        rows = self.db.fetchall('SELECT * FROM artists ORDER BY artist_id DESC')
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            self.table.setItem(r, 0, QTableWidgetItem(str(row['artist_id'])))
            self.table.setItem(r, 1, QTableWidgetItem(row['name'] or ''))
            self.table.setItem(r, 2, QTableWidgetItem(row['bio'] or ''))
        self.table.resizeColumnsToContents()

    def add_artist(self):
        dlg = ArtistDialog(self.db)
        if dlg.exec_():
            name, bio = dlg.name.text(), dlg.bio.toPlainText()
            if not name.strip():
                QMessageBox.warning(self, 'Ошибка', 'Введите имя художника')
                return
            self.db.execute('INSERT INTO artists (name,bio) VALUES (?,?)', (name, bio))
            self.load_data()

    def edit_artist(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.information(self, 'Инфо', 'Выберите художника для редактирования')
            return
        artist_id = int(self.table.item(sel[0].row(), 0).text())
        row = self.db.fetchone('SELECT * FROM artists WHERE artist_id=?', (artist_id,))
        dlg = ArtistDialog(self.db, row)
        if dlg.exec_():
            name, bio = dlg.name.text(), dlg.bio.toPlainText()
            self.db.execute('UPDATE artists SET name=?,bio=? WHERE artist_id=?', (name, bio, artist_id))
            self.load_data()

    def delete_artist(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.information(self, 'Инфо', 'Выберите художника для удаления')
            return
        artist_id = int(self.table.item(sel[0].row(), 0).text())
        reply = QMessageBox.question(self, 'Подтвердите', f'Удалить художника #{artist_id}?', QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.execute('DELETE FROM artists WHERE artist_id=?', (artist_id,))
            self.load_data()

class ArtistDialog(QtWidgets.QDialog):
    def __init__(self, db: DB, row=None):
        super().__init__(); self.db = db
        self.setWindowTitle('Художник')
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel('Имя'))
        self.name = QLineEdit(); layout.addWidget(self.name)
        layout.addWidget(QLabel('Биография'))
        self.bio = QTextEdit(); self.bio.setFixedHeight(120); layout.addWidget(self.bio)
        btns = QHBoxLayout(); ok = QPushButton('Сохранить'); cancel = QPushButton('Отмена'); btns.addWidget(ok); btns.addWidget(cancel); layout.addLayout(btns)
        ok.clicked.connect(self.accept); cancel.clicked.connect(self.reject)
        if row:
            self.name.setText(row['name'] or '')
            self.bio.setPlainText(row['bio'] or '')

# ---------- Выставки (как раньше) ----------
class ExhibitionsTab(QWidget):
    def __init__(self, db: DB):
        super().__init__(); self.db = db
        l = QVBoxLayout(); self.setLayout(l)
        self.table = QTableWidget(); self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(['ID', 'Название', 'Начало', 'Окончание', 'Место'])
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.verticalHeader().setVisible(False)
        l.addWidget(self.table)
        tools = ToolPanel(self, add_text='Добавить выставку', edit_text='Редактировать', del_text='Удалить')
        l.addWidget(tools)
        tools.add_btn.clicked.connect(self.add_exh)
        tools.edit_btn.clicked.connect(self.edit_exh)
        tools.del_btn.clicked.connect(self.del_exh)
        tools.refresh_btn.clicked.connect(self.load_data)
        self.load_data()

    def load_data(self):
        rows = self.db.fetchall('SELECT * FROM exhibitions ORDER BY exhibition_id DESC')
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            self.table.setItem(r, 0, QTableWidgetItem(str(row['exhibition_id'])))
            self.table.setItem(r, 1, QTableWidgetItem(row['name'] or ''))
            self.table.setItem(r, 2, QTableWidgetItem(row['start_date'] or ''))
            self.table.setItem(r, 3, QTableWidgetItem(row['end_date'] or ''))
            self.table.setItem(r, 4, QTableWidgetItem(row['location'] or ''))
        self.table.resizeColumnsToContents()

    def add_exh(self):
        dlg = ExhibitionDialog(self.db)
        if dlg.exec_():
            name = dlg.name.text(); start = dlg.start.date().toString('yyyy-MM-dd')
            end = dlg.end.date().toString('yyyy-MM-dd'); loc = dlg.location.text()
            if not name.strip():
                QMessageBox.warning(self, 'Ошибка', 'Введите название выставки')
                return
            self.db.execute('INSERT INTO exhibitions (name,start_date,end_date,location) VALUES (?,?,?,?)', (name, start, end, loc))
            self.load_data()

    def edit_exh(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.information(self, 'Инфо', 'Выберите выставку')
            return
        ex_id = int(self.table.item(sel[0].row(), 0).text())
        row = self.db.fetchone('SELECT * FROM exhibitions WHERE exhibition_id=?', (ex_id,))
        dlg = ExhibitionDialog(self.db, row)
        if dlg.exec_():
            name = dlg.name.text(); start = dlg.start.date().toString('yyyy-MM-dd')
            end = dlg.end.date().toString('yyyy-MM-dd'); loc = dlg.location.text()
            self.db.execute('UPDATE exhibitions SET name=?,start_date=?,end_date=?,location=? WHERE exhibition_id=?', (name, start, end, loc, ex_id))
            self.load_data()

    def del_exh(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.information(self, 'Инфо', 'Выберите выставку')
            return
        ex_id = int(self.table.item(sel[0].row(), 0).text())
        if QMessageBox.question(self, 'Подтвердите', f'Удалить выставку #{ex_id}?', QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.db.execute('DELETE FROM exhibitions WHERE exhibition_id=?', (ex_id,))
            self.load_data()

class ExhibitionDialog(QtWidgets.QDialog):
    def __init__(self, db: DB, row=None):
        super().__init__(); self.db = db
        self.setWindowTitle('Выставка')
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel('Название'))
        self.name = QLineEdit(); layout.addWidget(self.name)
        layout.addWidget(QLabel('Дата начала'))
        self.start = QDateEdit(); self.start.setCalendarPopup(True); layout.addWidget(self.start)
        layout.addWidget(QLabel('Дата окончания'))
        self.end = QDateEdit(); self.end.setCalendarPopup(True); layout.addWidget(self.end)
        layout.addWidget(QLabel('Место'))
        self.location = QLineEdit(); layout.addWidget(self.location)
        btns = QHBoxLayout(); ok = QPushButton('Сохранить'); cancel = QPushButton('Отмена'); btns.addWidget(ok); btns.addWidget(cancel); layout.addLayout(btns)
        ok.clicked.connect(self.accept); cancel.clicked.connect(self.reject)
        if row:
            self.name.setText(row['name'] or '')
            try:
                if row['start_date']:
                    self.start.setDate(QtCore.QDate.fromString(row['start_date'], 'yyyy-MM-dd'))
                if row['end_date']:
                    self.end.setDate(QtCore.QDate.fromString(row['end_date'], 'yyyy-MM-dd'))
            except Exception:
                pass
            self.location.setText(row['location'] or '')

# ---------- Картины: добавлено поле цена, изображение опционально ----------
class PaintingsTab(QWidget):
    def __init__(self, db: DB):
        super().__init__(); self.db = db
        l = QVBoxLayout(); self.setLayout(l)
        self.table = QTableWidget(); self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(['ID', 'Название', 'Художник', 'Выставка', 'Статус', 'Цена', 'Изображение'])
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        l.addWidget(self.table)

        view_btn = QPushButton('Просмотр изображения')
        tools = ToolPanel(self, add_text='Добавить картину', edit_text='Редактировать', del_text='Удалить', extra_buttons=[view_btn])
        l.addWidget(tools)

        tools.add_btn.clicked.connect(self.add_painting)
        tools.edit_btn.clicked.connect(self.edit_painting)
        tools.del_btn.clicked.connect(self.delete_painting)
        tools.refresh_btn.clicked.connect(self.load_data)
        view_btn.clicked.connect(self.view_image)

        self.load_data()

    def load_data(self):
        sql = '''SELECT p.*, a.name AS artist_name, e.name AS exhibition_name
                 FROM paintings p
                 LEFT JOIN artists a ON p.artist_id=a.artist_id
                 LEFT JOIN exhibitions e ON p.exhibition_id=e.exhibition_id
                 ORDER BY painting_id DESC'''
        rows = self.db.fetchall(sql)
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            self.table.setItem(r, 0, QTableWidgetItem(str(row['painting_id'])))
            self.table.setItem(r, 1, QTableWidgetItem(row['title'] or ''))
            self.table.setItem(r, 2, QTableWidgetItem(row['artist_name'] or ''))
            self.table.setItem(r, 3, QTableWidgetItem(row['exhibition_name'] or ''))
            self.table.setItem(r, 4, QTableWidgetItem(row['status'] or ''))
            price_display = f"{row['price']:.2f}" if row['price'] is not None else ''
            self.table.setItem(r, 5, QTableWidgetItem(price_display))
            self.table.setItem(r, 6, QTableWidgetItem(os.path.basename(row['image']) if row['image'] else ''))
        self.table.resizeColumnsToContents()

    def add_painting(self):
        dlg = PaintingDialog(self.db)
        if dlg.exec_():
            title = dlg.title.text(); desc = dlg.description.toPlainText()
            image_path = dlg.image_path; saved = save_image(image_path) if image_path else None
            artist_id = dlg.artist_id; exhibition_id = dlg.exhibition_id; status = dlg.status.currentText(); price = dlg.price.value()
            if not title.strip():
                QMessageBox.warning(self, 'Ошибка', 'Введите название картины')
                return
            if price <= 0:
                QMessageBox.warning(self, 'Ошибка', 'Цена должна быть больше 0')
                return
            self.db.execute('INSERT INTO paintings (title,description,image,artist_id,exhibition_id,status,price) VALUES (?,?,?,?,?,?,?)',
                            (title, desc, saved, artist_id, exhibition_id, status, price))
            self.load_data()

    def edit_painting(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.information(self, 'Инфо', 'Выберите картину')
            return
        pid = int(self.table.item(sel[0].row(), 0).text())
        row = self.db.fetchone('SELECT * FROM paintings WHERE painting_id=?', (pid,))
        dlg = PaintingDialog(self.db, row)
        if dlg.exec_():
            title = dlg.title.text(); desc = dlg.description.toPlainText(); image_path = dlg.image_path
            saved = None
            if image_path and not image_path.startswith(IMAGES_DIR):
                saved = save_image(image_path)
            artist_id = dlg.artist_id; exhibition_id = dlg.exhibition_id; status = dlg.status.currentText(); price = dlg.price.value()
            if not title.strip():
                QMessageBox.warning(self, 'Ошибка', 'Введите название картины')
                return
            if price <= 0:
                QMessageBox.warning(self, 'Ошибка', 'Цена должна быть больше 0')
                return
            if saved:
                self.db.execute('UPDATE paintings SET title=?,description=?,image=?,artist_id=?,exhibition_id=?,status=?,price=? WHERE painting_id=?',
                                (title, desc, saved, artist_id, exhibition_id, status, price, pid))
            else:
                self.db.execute('UPDATE paintings SET title=?,description=?,artist_id=?,exhibition_id=?,status=?,price=? WHERE painting_id=?',
                                (title, desc, artist_id, exhibition_id, status, price, pid))
            self.load_data()

    def delete_painting(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.information(self, 'Инфо', 'Выберите картину для удаления')
            return
        pid = int(self.table.item(sel[0].row(), 0).text())
        if QMessageBox.question(self, 'Подтвердите', f'Удалить картину #{pid}?', QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.db.execute('DELETE FROM paintings WHERE painting_id=?', (pid,))
            self.load_data()

    def view_image(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.information(self, 'Инфо', 'Выберите картину для просмотра')
            return
        pid = int(self.table.item(sel[0].row(), 0).text())
        row = self.db.fetchone('SELECT image FROM paintings WHERE painting_id=?', (pid,))
        img_path = row['image'] if row else None
        if not img_path:
            QMessageBox.information(self, 'Инфо', 'У этой картины нет изображения')
            return
        if not os.path.exists(img_path):
            QMessageBox.information(self, 'Инфо', 'Файл изображения не найден')
            return
        dlg = ImageViewer(img_path)
        dlg.exec_()

class PaintingDialog(QtWidgets.QDialog):
    def __init__(self, db: DB, row=None):
        super().__init__(); self.db = db; self.row = row
        self.image_path = None; self.artist_id = None; self.exhibition_id = None
        self.setWindowTitle('Картина')
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel('Название'))
        self.title = QLineEdit(); layout.addWidget(self.title)
        layout.addWidget(QLabel('Описание'))
        self.description = QTextEdit(); self.description.setFixedHeight(100); layout.addWidget(self.description)
        h = QHBoxLayout(); self.img_label = QLabel('Файл не выбран'); self.btn_browse = QPushButton('Выбрать изображение'); self.btn_browse.clicked.connect(self.browse_image); h.addWidget(self.img_label); h.addWidget(self.btn_browse); layout.addLayout(h)

        layout.addWidget(QLabel('Художник'))
        self.artist = QComboBox(); artists = self.db.fetchall('SELECT artist_id,name FROM artists')
        self.artist.addItem('', '')
        for a in artists:
            self.artist.addItem(a['name'], a['artist_id'])
        layout.addWidget(self.artist)

        layout.addWidget(QLabel('Выставка'))
        self.exhibition = QComboBox(); exs = self.db.fetchall('SELECT exhibition_id,name FROM exhibitions')
        self.exhibition.addItem('', '')
        for e in exs:
            self.exhibition.addItem(e['name'], e['exhibition_id'])
        layout.addWidget(self.exhibition)

        layout.addWidget(QLabel('Статус'))
        self.status = QComboBox(); self.status.addItems(['available', 'on display', 'sold']); layout.addWidget(self.status)

        layout.addWidget(QLabel('Цена'))
        self.price = QDoubleSpinBox(); self.price.setDecimals(2); self.price.setMaximum(100000000); self.price.setPrefix(''); layout.addWidget(self.price)

        btns = QHBoxLayout(); ok = QPushButton('Сохранить'); cancel = QPushButton('Отмена'); btns.addWidget(ok); btns.addWidget(cancel); layout.addLayout(btns)
        ok.clicked.connect(self.on_ok); cancel.clicked.connect(self.reject)

        if row:
            self.title.setText(row['title'] or '')
            self.description.setPlainText(row['description'] or '')
            self.img_label.setText(os.path.basename(row['image']) if row['image'] else 'Файл не выбран')
            self.image_path = row['image'] or None
            idx = self.artist.findData(row['artist_id'])
            if idx >= 0: self.artist.setCurrentIndex(idx)
            idx2 = self.exhibition.findData(row['exhibition_id'])
            if idx2 >= 0: self.exhibition.setCurrentIndex(idx2)
            if row['status']:
                sidx = self.status.findText(row['status'])
                if sidx >= 0: self.status.setCurrentIndex(sidx)
            try:
                if row['price'] is not None:
                    self.price.setValue(float(row['price']))
            except Exception:
                pass

    def browse_image(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Выберите изображение', '', 'Изображения (*.png *.jpg *.jpeg *.bmp)')
        if path:
            self.image_path = path
            self.img_label.setText(os.path.basename(path))

    def on_ok(self):
        aid = self.artist.currentData(); eid = self.exhibition.currentData()
        try:
            self.artist_id = int(aid) if aid else None
        except Exception:
            self.artist_id = None
        try:
            self.exhibition_id = int(eid) if eid else None
        except Exception:
            self.exhibition_id = None
        # Проверка цены будет в родительском коде при сохранении
        self.accept()

class ImageViewer(QtWidgets.QDialog):
    def __init__(self, path):
        super().__init__(); self.setWindowTitle('Изображение')
        self.setMinimumSize(600, 400)
        layout = QVBoxLayout(); self.setLayout(layout)
        lbl = QLabel(); pix = QtGui.QPixmap(path); lbl.setPixmap(pix.scaled(900, 900, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)); layout.addWidget(lbl)

# ---------- Продажи (без изменений логики) ----------
class SalesTab(QWidget):
    def __init__(self, db: DB):
        super().__init__(); self.db = db
        l = QVBoxLayout(); self.setLayout(l)
        self.table = QTableWidget(); self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(['ID', 'Картина', 'Покупатель', 'Дата', 'Цена', 'Продавец'])
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        l.addWidget(self.table)
        tools = ToolPanel(self, add_text='Добавить продажу', edit_text='Редактировать', del_text='Удалить')
        l.addWidget(tools)
        tools.add_btn.clicked.connect(self.add_sale)
        tools.del_btn.clicked.connect(self.del_sale)
        tools.refresh_btn.clicked.connect(self.load_data)
        self.load_data()

    def load_data(self):
        sql = '''SELECT s.*, p.title AS painting_title, u.full_name AS seller_name
                 FROM sales s
                 LEFT JOIN paintings p ON s.painting_id=p.painting_id
                 LEFT JOIN users u ON s.seller_id=u.user_id
                 ORDER BY sale_id DESC'''
        rows = self.db.fetchall(sql)
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            self.table.setItem(r, 0, QTableWidgetItem(str(row['sale_id'])))
            self.table.setItem(r, 1, QTableWidgetItem(row['painting_title'] or ''))
            self.table.setItem(r, 2, QTableWidgetItem(row['buyer_name'] or ''))
            self.table.setItem(r, 3, QTableWidgetItem(row['sale_date'] or ''))
            self.table.setItem(r, 4, QTableWidgetItem(str(row['sold_price'] or '')))
            self.table.setItem(r, 5, QTableWidgetItem(row['seller_name'] or ''))
        self.table.resizeColumnsToContents()

    def add_sale(self):
        dlg = SaleDialog(self.db)
        if dlg.exec_():
            pid = dlg.painting_id; buyer = dlg.buyer.text(); date = dlg.date.date().toString('yyyy-MM-dd')
            price = dlg.price.value(); seller = dlg.seller_id
            if not pid:
                QMessageBox.warning(self, 'Ошибка', 'Выберите картину')
                return
            self.db.execute('INSERT INTO sales (painting_id,buyer_name,sale_date,sold_price,seller_id) VALUES (?,?,?,?,?)', (pid, buyer, date, price, seller))
            self.db.execute('UPDATE paintings SET status=? WHERE painting_id=?', ('sold', pid))
            self.load_data()

    def del_sale(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.information(self, 'Инфо', 'Выберите продажу для удаления')
            return
        sid = int(self.table.item(sel[0].row(), 0).text())
        if QMessageBox.question(self, 'Подтвердите', f'Удалить запись продажи #{sid}?', QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.db.execute('DELETE FROM sales WHERE sale_id=?', (sid,))
            self.load_data()

class SaleDialog(QtWidgets.QDialog):
    def __init__(self, db: DB):
        super().__init__(); self.db = db
        self.painting_id = None; self.seller_id = None
        self.setWindowTitle('Добавить продажу')
        layout = QVBoxLayout(); self.setLayout(layout)
        self.painting = QComboBox(); paintings = self.db.fetchall('SELECT painting_id,title FROM paintings WHERE status<>"sold"')
        for p in paintings: self.painting.addItem(p['title'], p['painting_id'])
        layout.addWidget(QLabel('Картина'))
        layout.addWidget(self.painting)
        layout.addWidget(QLabel('Покупатель'))
        self.buyer = QLineEdit(); layout.addWidget(self.buyer)
        layout.addWidget(QLabel('Дата'))
        self.date = QDateEdit(); self.date.setCalendarPopup(True); self.date.setDate(QtCore.QDate.currentDate()); layout.addWidget(self.date)
        layout.addWidget(QLabel('Цена'))
        self.price = QDoubleSpinBox(); self.price.setDecimals(2); self.price.setMaximum(100000000); layout.addWidget(self.price)
        layout.addWidget(QLabel('Продавец'))
        self.seller = QComboBox(); users = self.db.fetchall('SELECT user_id,full_name FROM users')
        for u in users: self.seller.addItem(u['full_name'] or '', u['user_id'])
        layout.addWidget(self.seller)
        btns = QHBoxLayout(); ok = QPushButton('Сохранить'); cancel = QPushButton('Отмена'); btns.addWidget(ok); btns.addWidget(cancel); layout.addLayout(btns)
        ok.clicked.connect(self.on_ok); cancel.clicked.connect(self.reject)

    def on_ok(self):
        self.painting_id = self.painting.currentData(); self.seller_id = self.seller.currentData(); self.accept()

# ---------- Пользователи (как раньше) ----------
class UsersTab(QWidget):
    def __init__(self, db: DB):
        super().__init__(); self.db = db
        l = QVBoxLayout(); self.setLayout(l)
        self.table = QTableWidget(); self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(['ID', 'Логин', 'Полное имя', 'Роль'])
        self.table.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        l.addWidget(self.table)
        tools = ToolPanel(self, add_text='Добавить пользователя', edit_text='Редактировать', del_text='Удалить')
        l.addWidget(tools)
        tools.add_btn.clicked.connect(self.add_user)
        tools.edit_btn.clicked.connect(self.edit_user)
        tools.del_btn.clicked.connect(self.del_user)
        tools.refresh_btn.clicked.connect(self.load_data)
        self.load_data()

    def load_data(self):
        rows = self.db.fetchall('SELECT * FROM users ORDER BY user_id DESC')
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            self.table.setItem(r, 0, QTableWidgetItem(str(row['user_id'])))
            self.table.setItem(r, 1, QTableWidgetItem(row['username'] or ''))
            self.table.setItem(r, 2, QTableWidgetItem(row['full_name'] or ''))
            self.table.setItem(r, 3, QTableWidgetItem(row['role'] or ''))
        self.table.resizeColumnsToContents()

    def add_user(self):
        dlg = UserDialog(self.db)
        if dlg.exec_():
            username = dlg.username.text(); password = dlg.password.text(); role = dlg.role.currentText(); fullname = dlg.fullname.text()
            if not username.strip():
                QMessageBox.warning(self, 'Ошибка', 'Введите логин')
                return
            self.db.execute('INSERT INTO users (username,password,role,full_name) VALUES (?,?,?,?)', (username, password, role, fullname))
            self.load_data()

    def edit_user(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.information(self, 'Инфо', 'Выберите пользователя')
            return
        uid = int(self.table.item(sel[0].row(), 0).text())
        row = self.db.fetchone('SELECT * FROM users WHERE user_id=?', (uid,))
        dlg = UserDialog(self.db, row)
        if dlg.exec_():
            username = dlg.username.text(); password = dlg.password.text(); role = dlg.role.currentText(); fullname = dlg.fullname.text()
            self.db.execute('UPDATE users SET username=?,password=?,role=?,full_name=? WHERE user_id=?', (username, password, role, fullname, uid))
            self.load_data()

    def del_user(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.information(self, 'Инфо', 'Выберите пользователя')
            return
        uid = int(self.table.item(sel[0].row(), 0).text())
        if QMessageBox.question(self, 'Подтвердите', f'Удалить пользователя #{uid}?', QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.db.execute('DELETE FROM users WHERE user_id=?', (uid,))
            self.load_data()

class UserDialog(QtWidgets.QDialog):
    def __init__(self, db: DB, row=None):
        super().__init__(); self.db = db
        self.setWindowTitle('Пользователь')
        layout = QVBoxLayout(); self.setLayout(layout)
        layout.addWidget(QLabel('Логин'))
        self.username = QLineEdit(); layout.addWidget(self.username)
        layout.addWidget(QLabel('Пароль'))
        self.password = QLineEdit(); self.password.setEchoMode(QLineEdit.Password); layout.addWidget(self.password)
        layout.addWidget(QLabel('Полное имя'))
        self.fullname = QLineEdit(); layout.addWidget(self.fullname)
        layout.addWidget(QLabel('Роль'))
        self.role = QComboBox(); self.role.addItems(['admin', 'seller', 'viewer']); layout.addWidget(self.role)
        btns = QHBoxLayout(); ok = QPushButton('Сохранить'); cancel = QPushButton('Отмена'); btns.addWidget(ok); btns.addWidget(cancel); layout.addLayout(btns)
        ok.clicked.connect(self.accept); cancel.clicked.connect(self.reject)
        if row:
            self.username.setText(row['username'] or '')
            self.password.setText(row['password'] or '')
            self.fullname.setText(row['full_name'] or '')
            idx = self.role.findText(row['role'] or '')
            if idx >= 0: self.role.setCurrentIndex(idx)

# ---------- Инициализация (seed) ----------
def seed(db: DB):
    if not db.fetchone('SELECT 1 FROM users LIMIT 1'):
        db.execute('INSERT INTO users (username,password,role,full_name) VALUES (?,?,?,?)', ('admin', 'admin', 'admin', 'Администратор'))
    if not db.fetchone('SELECT 1 FROM artists LIMIT 1'):
        db.execute('INSERT INTO artists (name,bio) VALUES (?,?)', ('Иван Иванов', 'Современный художник'))
    if not db.fetchone('SELECT 1 FROM exhibitions LIMIT 1'):
        db.execute('INSERT INTO exhibitions (name,start_date,end_date,location) VALUES (?,?,?,?)', ('Осенняя выставка', '2024-09-01', '2024-11-30', 'Главный зал'))

# ---------- Точка входа ----------
def main():
    app = QApplication(sys.argv)
    db = DB()
    seed(db)
    w = MainWindow(db)
    w.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
