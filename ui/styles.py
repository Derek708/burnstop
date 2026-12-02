APP_STYLE = """
QWidget { background: #0c1220; color: #e8edf5; font-family: 'Segoe UI'; font-size: 13px; }
QMainWindow, QDialog { background: #0c1220; }
QFrame#Sidebar { background: #111a2b; border-right: 1px solid #263349; }
QFrame#Card, QFrame#Panel { background: #151f32; border: 1px solid #293851; border-radius: 14px; }
QFrame#AccentCard { background: #12362f; border: 1px solid #1e5d50; border-radius: 14px; }
QFrame#WarningCard { background: #3a2a16; border: 1px solid #6b4c20; border-radius: 14px; }
QLabel#Title { font-size: 28px; font-weight: 700; color: #f8fafc; }
QLabel#SectionTitle { font-size: 17px; font-weight: 700; color: #f8fafc; }
QLabel#Subtitle { color: #9cabc0; line-height: 1.35; }
QLabel#Eyebrow { color: #6ee7b7; font-size: 11px; font-weight: 700; }
QLabel#Metric { font-size: 25px; font-weight: 700; color: #f8fafc; }
QLabel#MetricLabel { color: #9cabc0; }
QLabel#Brand { font-size: 20px; font-weight: 800; color: #6ee7b7; padding: 8px; }
QPushButton { background: transparent; border: 0; border-radius: 9px; padding: 11px 14px; text-align: left; }
QPushButton:hover { background: #1c2940; }
QPushButton:checked { background: #173c36; color: #7cf0ca; font-weight: 700; }
QPushButton#Primary { background: #34d399; color: #052e26; text-align: center; font-weight: 700; padding: 10px 18px; }
QPushButton#Primary:hover { background: #6ee7b7; }
QPushButton#Secondary { background: #223149; border: 1px solid #344763; text-align: center; font-weight: 600; }
QPushButton#Secondary:hover { background: #2b3d58; }
QPushButton#Danger { color: #fda4af; background: #3a1c27; text-align: center; }
QLineEdit, QSpinBox, QTimeEdit, QComboBox { background: #0e1728; border: 1px solid #34445e; border-radius: 8px; padding: 8px; min-height: 20px; }
QLineEdit:focus, QSpinBox:focus, QTimeEdit:focus, QComboBox:focus { border: 1px solid #34d399; }
QCheckBox { spacing: 9px; }
QTableWidget { background: #101929; alternate-background-color: #142036; border: 1px solid #293851; border-radius: 10px; gridline-color: #26354d; selection-background-color: #1f5a4d; }
QHeaderView::section { background: #18243a; color: #aebbd0; border: 0; padding: 9px; font-weight: 600; }
QProgressBar { background: #0e1728; border: 0; border-radius: 5px; height: 10px; text-align: center; }
QProgressBar::chunk { background: #34d399; border-radius: 5px; }
QScrollArea { border: 0; }
QToolTip { background: #18243a; color: #f8fafc; border: 1px solid #41516d; padding: 6px; }
"""
