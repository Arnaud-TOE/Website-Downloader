# WebVacuum Pro — Aspirateur Web

## English

### Overview
WebVacuum Pro (a.k.a. "Aspirateur Web") is a small desktop application written in Python that lets you download a website for offline browsing. It uses a PyQt6 GUI to configure and control scraping, `requests` and `BeautifulSoup` to parse and save HTML and resources, and Selenium to render pages that require JavaScript.

### Key Features
- Graphical user interface (PyQt6) for easy configuration and control.
- Recursive site crawling with configurable depth or a full-site mode.
- Saves HTML pages and linked resources (CSS, JS, images, fonts, media) into a local folder structure.
- Respects `robots.txt` when possible and supports crawl-delay.
- Uses Selenium (headless Chrome) to capture dynamic, JavaScript-rendered content.

### Project Structure
- `main.py` — App entrypoint (creates the QApplication and shows the main window).
- `gui/main_window.py` — PyQt6 main window, controls, and threading logic for scraping.
- `gui/styles.qss` — Optional Qt style sheet applied to the UI.
- `core/scraper.py` — `WebScraper` class: crawling, downloading, saving pages and resources.
- `requirements.txt` — Python dependencies.

### Requirements
- Python 3.10+ recommended.
- Packages in `requirements.txt`:
  - PyQt6
  - beautifulsoup4
  - requests
  - selenium
- A recent Google Chrome or Chromium browser.
- ChromeDriver compatible with your Chrome version (available on PATH), or configure a driver manager.

Note: Selenium will attempt to launch `webdriver.Chrome()`; ensure a chromedriver binary is available in your PATH or modify `core/scraper.py` to use a different webdriver or driver manager (e.g., `webdriver_manager`).

### Installation
1. Create and activate a virtual environment (recommended):

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# PowerShell
. .venv\Scripts\Activate.ps1
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Make sure Chrome and chromedriver are installed and compatible.

### Usage
- From a terminal in the project folder:

```bash
python main.py
```

- The GUI lets you:
  - Choose a local output folder for saved files.
  - Enter the website URL to scrape.
  - Choose a crawl depth or enable "Scrape full site" mode.
  - Start, pause, resume, and stop the scraping process.

After completion, the scraped site tree is saved under the selected output folder.

### Notes & Limitations
- The scraper attempts to respect `robots.txt`, but behavior may vary depending on robots rules and parser availability.
- The current Selenium usage launches headless Chrome and waits a fixed time (`wait_time=8s`) for JS to render; this may need tuning for some sites.
- Large or multimedia-heavy sites may require a lot of disk space and time.
- No authentication, rate-limiting beyond crawl-delay, or advanced anti-bot handling is implemented.

### Contributing
- Bug reports, improvements, or pull requests are welcome. Describe the OS, Python version, and steps to reproduce.


---

## Français

### Présentation
WebVacuum Pro ("Aspirateur Web") est une application de bureau en Python permettant de sauvegarder un site web pour une navigation hors-ligne. Elle offre une interface graphique en PyQt6 pour configurer et piloter l'aspiration, utilise `requests` et `BeautifulSoup` pour parser et sauvegarder les pages et ressources, et Selenium pour récupérer les pages nécessitant JavaScript.

### Fonctionnalités principales
- Interface graphique (PyQt6) simple d'utilisation.
- Exploration récursive du site avec profondeur configurable ou mode "aspirer tout".
- Sauvegarde des pages HTML et ressources liées (CSS, JS, images, polices, médias) dans une arborescence locale.
- Respect (dans la mesure du possible) du fichier `robots.txt` et gestion du `crawl-delay`.
- Utilise Selenium (Chrome headless) pour capturer le contenu rendu par JavaScript.

### Structure du projet
- `main.py` — point d'entrée de l'application (création du QApplication et affichage de la fenêtre principale).
- `gui/main_window.py` — fenêtre principale PyQt6, contrôles et logique de threading pour le scraping.
- `gui/styles.qss` — feuille de style Qt optionnelle.
- `core/scraper.py` — classe `WebScraper` : crawl, téléchargement et sauvegarde des pages et ressources.
- `requirements.txt` — dépendances Python.

### Prérequis
- Python 3.10+ recommandé.
- Packages listés dans `requirements.txt` : PyQt6, beautifulsoup4, requests, selenium.
- Navigateur Google Chrome ou Chromium récent.
- ChromeDriver compatible (placé dans le PATH) ou gestion via un driver manager.

Remarque : Selenium utilise `webdriver.Chrome()` dans ce projet ; assurez-vous que `chromedriver` est accessible via le PATH ou adaptez `core/scraper.py` pour utiliser un gestionnaire de drivers.

### Installation
1. Créez et activez un environnement virtuel (recommandé) :

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# PowerShell
. .venv\Scripts\Activate.ps1
```

2. Installez les dépendances :

```bash
pip install -r requirements.txt
```

3. Vérifiez que Chrome et chromedriver sont installés et compatibles.

### Utilisation
- Depuis un terminal dans le dossier du projet :

```bash
python main.py
```

- L'interface permet de :
  - Choisir un dossier de sortie pour les fichiers sauvegardés.
  - Saisir l'URL du site à aspirer.
  - Définir une profondeur d'exploration ou activer le mode "Aspirer tout".
  - Démarrer, mettre en pause, reprendre ou arrêter l'aspiration.

Après exécution, l'arborescence du site est sauvegardée dans le dossier de sortie choisi.

### Remarques & limitations
- Le scraper tente de respecter `robots.txt`, mais le résultat dépendra des règles définies par le site.
- L'utilisation actuelle de Selenium lance Chrome en headless et attend un temps fixe (`wait_time=8s`) ; il peut être nécessaire d'ajuster ce délai pour certains sites.
- Les sites volumineux ou riches en médias nécessitent beaucoup d'espace disque et de temps.
- Aucune fonctionnalité d'authentification avancée, de gestion anti-bot ou de limitation de débit n'est fournie.

### Contribution
- Les rapports de bugs, améliorations et pull requests sont les bienvenus. Indiquez l'OS, la version de Python et les étapes pour reproduire le problème.

