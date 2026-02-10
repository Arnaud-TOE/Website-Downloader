from PyQt6.QtGui import QIntValidator
from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QLabel, 
    QLineEdit, QPushButton, QFileDialog, 
    QTextEdit, QProgressBar, QMessageBox, QCheckBox,
    QHBoxLayout
)
from core.scraper import WebScraper
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QPalette
import os

class ScrapingThread(QThread):
    update_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(bool)

    def __init__(self, scraper, start_url, max_depth, scrape_all):
        super().__init__()
        self.scraper = scraper
        self.start_url = start_url
        self.max_depth = max_depth
        self.scrape_all = scrape_all

    def run(self):
        try:
            self.scraper.scrape(
                self.start_url,
                max_depth=self.max_depth,
                scrape_all=self.scrape_all,
                progress_callback=lambda msg: self.update_signal.emit(msg)
            )
            self.finished_signal.emit(True)
        except Exception as e:
            self.update_signal.emit(f"ERREUR: {str(e)}")
            self.finished_signal.emit(False)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("WebVacuum Pro - Aspirateur Web")
        self.setGeometry(100, 100, 1000, 800)
        self.output_dir = None
        self.scraping_thread = None
        self.scraper = None
        
        # Charger le style QSS
        self.load_stylesheet()
        
        # Configurer la palette de couleurs
        self.setup_palette()
        
        self.init_ui()

    def load_stylesheet(self):
        """Charge le fichier QSS externe"""
        try:
            qss_path = os.path.join(os.path.dirname(__file__), 'styles.qss')
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print(f"Erreur de chargement du QSS: {str(e)}")
            # Style de secours minimal
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #f5f7fa;
                    font-family: 'Segoe UI';
                }
                QLabel {
                    color: #37474f;
                }
            """)

    def setup_palette(self):
        """Configure la palette de couleurs Material Design"""
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(245, 247, 250))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(55, 71, 79))
        palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(233, 235, 239))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(55, 71, 79))
        palette.setColor(QPalette.ColorRole.Text, QColor(55, 71, 79))
        palette.setColor(QPalette.ColorRole.Button, QColor(92, 107, 192))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(187, 222, 251))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(0, 0, 0))
        self.setPalette(palette)

    def init_ui(self):
        main_widget = QWidget()
        main_widget.setObjectName("mainWidget")
        layout = QVBoxLayout()
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        # Titre
        title = QLabel("WebVacuum Pro")
        title.setObjectName("appTitle")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Sélection du dossier
        self.folder_label = QLabel("Dossier de sauvegarde: Non sélectionné")
        self.btn_choose_dir = QPushButton("📁 Choisir le dossier")
        self.btn_choose_dir.setObjectName("folderButton")
        layout.addWidget(self.folder_label)
        layout.addWidget(self.btn_choose_dir)

        # Configuration du scraping
        url_label = QLabel("URL du site à aspirer:")
        layout.addWidget(url_label)
        
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://exemple.com")
        self.url_input.setObjectName("urlInput")
        layout.addWidget(self.url_input)

        # Option "Aspirer tout"
        self.scrape_all_checkbox = QCheckBox("Aspirer tout le site (ignorer la profondeur)")
        self.scrape_all_checkbox.setObjectName("scrapeAllCheckbox")
        layout.addWidget(self.scrape_all_checkbox)

        depth_label = QLabel("Profondeur d'aspiration (si non cochée ci-dessus):")
        layout.addWidget(depth_label)
        
        self.depth_input = QLineEdit("2")
        self.depth_input.setValidator(QIntValidator(0, 100))
        self.depth_input.setObjectName("depthInput")
        layout.addWidget(self.depth_input)

        # Boutons de contrôle
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.btn_start = QPushButton("▶ Démarrer l'aspiration")
        self.btn_start.setObjectName("startButton")
        
        self.btn_pause = QPushButton("⏸ Suspendre")
        self.btn_pause.setObjectName("pauseButton")
        self.btn_pause.setEnabled(False)
        
        self.btn_stop = QPushButton("⏹ Arrêter")
        self.btn_stop.setObjectName("stopButton")
        self.btn_stop.setEnabled(False)
        
        btn_layout.addWidget(self.btn_start)
        btn_layout.addWidget(self.btn_pause)
        btn_layout.addWidget(self.btn_stop)
        layout.addLayout(btn_layout)

        # Barre de progression
        self.progress = QProgressBar()
        self.progress.setObjectName("progressBar")
        layout.addWidget(self.progress)

        # Journal d'activité
        log_label = QLabel("Journal:")
        layout.addWidget(log_label)
        
        self.log_area = QTextEdit()
        self.log_area.setObjectName("logArea")
        self.log_area.setReadOnly(True)
        layout.addWidget(self.log_area)

        # Connecter les signaux
        self.btn_choose_dir.clicked.connect(self.choose_directory)
        self.btn_start.clicked.connect(self.start_scraping)
        self.btn_pause.clicked.connect(self.pause_scraping)
        self.btn_stop.clicked.connect(self.stop_scraping)

        main_widget.setLayout(layout)
        self.setCentralWidget(main_widget)

        # Afficher 0% au démarrage
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFormat("%p%")

    def choose_directory(self):
        dir_path = QFileDialog.getExistingDirectory(
            self, 
            "Sélectionner le dossier de sauvegarde",
            os.path.expanduser("~")
        )
        if dir_path:
            self.output_dir = dir_path
            self.folder_label.setText(f"Dossier de sauvegarde: {dir_path}")

    def start_scraping(self):
        if not self.output_dir:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un dossier de sauvegarde")
            return

        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer une URL valide")
            return

        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        try:
            depth = int(self.depth_input.text())
        except ValueError:
            depth = 2

        self.log_area.append(f"⏳ Début de l'aspiration de {url}")
        if self.scrape_all_checkbox.isChecked():
            self.log_area.append("→ Mode: Aspiration complète du site")
        else:
            self.log_area.append(f"→ Profondeur: {depth}")

        self.btn_start.setEnabled(False)
        self.btn_pause.setEnabled(True)
        self.btn_stop.setEnabled(True)
        self.btn_choose_dir.setEnabled(False)

        self.scraper = WebScraper(self.output_dir)
        self.scraping_thread = ScrapingThread(
            self.scraper, 
            url, 
            depth,
            self.scrape_all_checkbox.isChecked()
        )
        self.scraping_thread.update_signal.connect(self.update_log)
        self.scraping_thread.finished_signal.connect(self.scraping_finished)
        self.scraping_thread.start()

        self.progress.setRange(0, 0)  # Barre animée (indéterminée)

    def pause_scraping(self):
        if self.scraper:
            self.scraper.pause_scraping()
            self.btn_pause.setText("▶ Reprendre")
            self.btn_pause.clicked.disconnect()
            self.btn_pause.clicked.connect(self.resume_scraping)
            self.log_area.append("⏸ Aspiration suspendue")
            self.progress.setRange(0, 100)
            # Garde la valeur actuelle, mais affiche juste "En pause"
            self.progress.setFormat("En pause")

    def resume_scraping(self):
        if self.scraper:
            self.scraper.resume_scraping()
            self.btn_pause.setText("⏸ Suspendre")
            self.btn_pause.clicked.disconnect()
            self.btn_pause.clicked.connect(self.pause_scraping)
            self.log_area.append("▶ Aspiration reprise")
            # Remet la barre en mode animée (indéterminée)
            self.progress.setRange(0, 0)

    def stop_scraping(self):
        if self.scraper:
            self.scraper.stop_scraping()
        if self.scraping_thread and self.scraping_thread.isRunning():
            self.scraping_thread.terminate()
            self.log_area.append("⏹ Aspiration arrêtée par l'utilisateur")
            self.scraping_finished(False)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setFormat("%p%")  # <-- Barre vide

    def update_log(self, message):
        self.log_area.append(message)
        self.log_area.verticalScrollBar().setValue(
            self.log_area.verticalScrollBar().maximum()
        )

    def scraping_finished(self, success):
        self.btn_start.setEnabled(True)
        self.btn_pause.setEnabled(False)
        self.btn_stop.setEnabled(False)
        self.btn_choose_dir.setEnabled(True)
        self.btn_pause.setText("⏸ Suspendre")
        self.progress.setRange(0, 100)
        self.progress.setValue(100)
        self.progress.setFormat("100%")  # <-- Affiche "100%"
        if success:
            self.log_area.append("✅ Aspiration terminée avec succès!")
            QMessageBox.information(
                self, 
                "Terminé", 
                f"Le site a été sauvegardé dans:\n{self.output_dir}\n\n"
                "Vous pouvez maintenant naviguer hors ligne."
            )

    def closeEvent(self, event):
        if hasattr(self, 'scraping_thread') and self.scraping_thread and self.scraping_thread.isRunning():
            reply = QMessageBox.question(
                self,
                "Aspiration en cours",
                "Un processus de scraping est en cours. Voulez-vous vraiment quitter?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.stop_scraping()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()