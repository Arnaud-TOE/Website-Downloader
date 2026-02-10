import os
import requests
import time
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from requests.exceptions import RequestException
from urllib.robotparser import RobotFileParser
from pathlib import Path

# Ajout des imports Selenium
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

class WebScraper:
    def __init__(self, output_dir):
        self.output_dir = output_dir
        self.visited_urls = set()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'WebVacuum/1.0 (+https://example.com/bot)'
        })
        self.robots_parser = None
        self.should_pause = False
        self.should_stop = False
        self.crawl_delay = 3  # Délai par défaut entre les requêtes

    def check_robots_txt(self, base_url):
        """Vérifie et parse le fichier robots.txt"""
        self.robots_parser = RobotFileParser()
        robots_url = urljoin(base_url, '/robots.txt')
        try:
            self.robots_parser.set_url(robots_url)
            self.robots_parser.read()
            self.crawl_delay = self.robots_parser.crawl_delay('*') or 3
            return True
        except Exception:
            return False

    def scrape(self, start_url, max_depth=2, scrape_all=False, progress_callback=None):
        """Fonction principale de scraping"""
        if not self._validate_url(start_url):
            raise ValueError("URL invalide")

        self.check_robots_txt(start_url)
        base_domain = urlparse(start_url).netloc
        
        queue = [(start_url, max_depth if not scrape_all else float('inf'))]
        
        while queue and not self.should_stop:
            while self.should_pause:
                time.sleep(1)
                continue
                
            url, depth = queue.pop(0)
            
            if self._should_skip(url, base_domain, depth):
                continue
                
            self.visited_urls.add(url)
            
            try:
                if progress_callback:
                    progress_callback(f"Traitement: {url}")
                
                # Respect du crawl-delay
                time.sleep(self.crawl_delay)
                
                # Récupération du contenu de la page
                response = self.session.get(url, timeout=30)
                if response.status_code == 200:
                    content_type = response.headers.get('Content-Type', '')
                    
                    if 'text/html' in content_type:
                        # Utilise Selenium pour récupérer le HTML dynamique
                        html = self._get_dynamic_html(url)
                        # Crée un faux objet response compatible avec BeautifulSoup
                        class FakeResponse:
                            def __init__(self, html):
                                self.content = html.encode('utf-8')
                        fake_response = FakeResponse(html)
                        self._process_html(url, fake_response, queue, depth, scrape_all)
                    else:
                        self._download_resource(url, response)
                        
            except RequestException as e:
                if progress_callback:
                    progress_callback(f"Erreur sur {url}: {str(e)}")

    def _should_skip(self, url, base_domain, depth):
        """Détermine si l'URL doit être ignorée"""
        parsed_url = urlparse(url)
        return (url in self.visited_urls or 
                depth < 0 or
                parsed_url.netloc != base_domain or
                (self.robots_parser and not self.robots_parser.can_fetch('WebVacuum', url)) or
                url.startswith(('mailto:', 'tel:', 'javascript:')))

    def _process_html(self, url, response, queue, depth, scrape_all):
        """Traite une page HTML"""
        soup = BeautifulSoup(response.content, 'html.parser')
        self._save_page(url, soup)
        
        if not scrape_all and depth <= 0:
            return
            
        # Télécharge toutes les ressources
        for tag in soup.find_all(['link', 'script', 'img', 'a', 'source']):
            if tag.name == 'link' and 'stylesheet' in tag.get('rel', []):
                # Fichiers CSS
                resource_url = urljoin(url, tag['href'])
                self._download_resource(resource_url)
            elif tag.name == 'script' and tag.get('src'):
                # Fichiers JS externes
                resource_url = urljoin(url, tag['src'])
                self._download_resource(resource_url)
            elif tag.name in ('img', 'source') and tag.get('src'):
                # Images et médias
                resource_url = urljoin(url, tag['src'])
                self._download_resource(resource_url)
            elif tag.name == 'a' and tag.get('href'):
                # Liens vers autres pages ou ressources
                resource_url = urljoin(url, tag['href'])
                if resource_url not in self.visited_urls:
                    queue.append((resource_url, depth - 1))

    def _download_resource(self, url, response=None):
        """Télécharge une ressource (CSS, JS, images, etc.)"""
        if url in self.visited_urls:
            return
            
        self.visited_urls.add(url)
        
        try:
            if response is None:
                time.sleep(self.crawl_delay)
                response = self.session.get(url, timeout=30)
            
            if response.status_code == 200:
                content_type = response.headers.get('Content-Type', '')
                parsed_url = urlparse(url)
                extension = Path(parsed_url.path).suffix.lower()
                
                # Détection du type de fichier
                if 'text/css' in content_type or extension == '.css':
                    self._save_text_file(url, response.content, 'css')
                elif 'javascript' in content_type or extension == '.js':
                    self._save_text_file(url, response.content, 'js')
                elif extension in ('.pdf', '.jpg', '.jpeg', '.png', '.gif', 
                                 '.mp4', '.mp3', '.avi', '.webp', '.svg', 
                                 '.woff', '.woff2', '.ttf', '.eot', '.otf'):
                    self._save_binary_file(url, response.content)
                
        except RequestException as e:
            print(f"Erreur lors du téléchargement de {url}: {str(e)}")

    def _save_page(self, url, soup):
        """Sauvegarde une page HTML"""
        save_path = self._get_save_path(url, is_html=True)
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        # Convertit les liens absolus en relatifs
        for tag in soup.find_all(['a', 'link', 'script', 'img'], href=True) + \
                   soup.find_all(['img', 'script', 'source'], src=True):
            attr = 'href' if 'href' in tag.attrs else 'src'
            absolute_url = urljoin(url, tag[attr])
            if urlparse(absolute_url).netloc == urlparse(url).netloc:
                relative_path = os.path.relpath(
                    self._get_save_path(absolute_url),
                    start=os.path.dirname(save_path)
                ).replace('\\', '/')
                tag[attr] = relative_path
        
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write(str(soup))

    def _save_text_file(self, url, content, file_type):
        """Sauvegarde les fichiers texte (CSS, JS)"""
        save_path = self._get_save_path(url)
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        decoded_content = content.decode('utf-8') if isinstance(content, bytes) else content
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write(decoded_content)

    def _save_binary_file(self, url, content):
        """Sauvegarde les fichiers binaires"""
        save_path = self._get_save_path(url)
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, 'wb') as f:
            f.write(content)

    def _get_save_path(self, url, is_html=False):
        """Génère le chemin de sauvegarde local"""
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        path = parsed_url.path[1:] or "index"
        
        if is_html and not path.endswith('.html'):
            path += '.html'
            
        # Nettoyage du chemin
        path = path.replace('?', '_').replace('=', '_')
        dir_parts = [self.output_dir, domain] + path.split('/')[:-1]
        save_dir = os.path.join(*dir_parts)
        filename = path.split('/')[-1]
        
        return os.path.join(save_dir, filename)

    def pause_scraping(self):
        """Met en pause le scraping"""
        self.should_pause = True

    def resume_scraping(self):
        """Reprend le scraping"""
        self.should_pause = False

    def stop_scraping(self):
        """Arrête définitivement le scraping"""
        self.should_stop = True

    def _validate_url(self, url):
        """Valide l'URL"""
        parsed = urlparse(url)
        return all([parsed.scheme, parsed.netloc])

    def _get_dynamic_html(self, url, wait_time=8): 
        """Récupère le HTML après exécution du JavaScript avec Selenium"""
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        driver = webdriver.Chrome(options=options)
        driver.get(url)
        time.sleep(wait_time)  # Attendre le chargement JS (8s)
        html = driver.page_source
        driver.quit()
        return html
