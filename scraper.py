#!/usr/bin/env python3
"""
Script optimisé pour scraper les invocations islamiques depuis daralathar.fr
"""

import json
import re
import time
from typing import List, Dict, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm


class AdhkarScraper:
    """Scraper pour les invocations (adhkars) depuis daralathar.fr"""

    def __init__(self, base_url: str = "https://www.daralathar.fr/sahih-al-adhkars/"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.invocations = []
        self.invocation_id = 1

    def fetch_page(self, url: str, max_retries: int = 3) -> Optional[str]:
        """
        Récupère le contenu d'une page avec retry logic

        Args:
            url: URL à récupérer
            max_retries: Nombre maximum de tentatives

        Returns:
            Contenu HTML de la page ou None en cas d'erreur
        """
        for attempt in range(max_retries):
            try:
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                return response.text
            except requests.RequestException as e:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    print(f"Erreur lors de la récupération de {url}: {e}")
                    print(f"Nouvelle tentative dans {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    print(f"Échec après {max_retries} tentatives: {url}")
                    return None
        return None

    def extract_category_from_title(self, soup: BeautifulSoup) -> str:
        """
        Extrait la catégorie depuis le titre de la page

        Args:
            soup: BeautifulSoup object de la page

        Returns:
            Catégorie extraite
        """
        # Chercher dans les h3 avec class="title"
        title_elem = soup.find('h3', class_='title')
        if title_elem:
            return title_elem.get_text(strip=True)

        # Fallback: chercher dans le titre de la page
        page_title = soup.find('title')
        if page_title:
            return page_title.get_text(strip=True)

        return "Catégorie inconnue"

    def extract_links_from_main_page(self) -> List[Dict[str, str]]:
        """
        Extrait tous les liens vers les pages d'invocations depuis la page principale

        Returns:
            Liste de dictionnaires contenant l'URL et la catégorie
        """
        print(f"Récupération de la page principale: {self.base_url}")
        html = self.fetch_page(self.base_url)

        if not html:
            print("Impossible de récupérer la page principale")
            return []

        soup = BeautifulSoup(html, 'lxml')
        links = []

        # Extraire tous les chapitres et leurs liens
        chapters = soup.find_all('h3', class_='title')

        for chapter in chapters:
            chapter_title = chapter.get_text(strip=True)

            # Trouver la liste ul qui suit ce chapitre
            ul_list = chapter.find_next('ul', class_='styled-list')

            if ul_list:
                # Extraire tous les liens dans cette liste
                for li in ul_list.find_all('li'):
                    link = li.find('a')
                    if link and link.get('href'):
                        href = link.get('href')
                        # Vérifier que c'est un lien vers sahih_al_adhkars
                        if 'sahih_al_adhkars' in href:
                            links.append({
                                'url': href,
                                'category': chapter_title,
                                'subcategory': link.get_text(strip=True)
                            })

        print(f"✓ {len(links)} liens trouvés")
        return links

    def clean_text(self, text: str) -> str:
        """
        Nettoie le texte en supprimant les espaces multiples et retours à la ligne

        Args:
            text: Texte à nettoyer

        Returns:
            Texte nettoyé
        """
        if not text:
            return ""
        # Remplacer les espaces multiples par un seul espace
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def extract_invocations_from_page(self, url: str, category: str, subcategory: str) -> List[Dict]:
        """
        Extrait toutes les invocations d'une page donnée

        Args:
            url: URL de la page
            category: Catégorie principale (chapitre)
            subcategory: Sous-catégorie (titre du lien)

        Returns:
            Liste d'invocations extraites
        """
        html = self.fetch_page(url)

        if not html:
            return []

        soup = BeautifulSoup(html, 'lxml')
        invocations = []

        # Trouver le div post-excerpt
        post_excerpt = soup.find('div', class_='post-excerpt')

        if not post_excerpt:
            print(f"  ⚠ Aucun contenu trouvé dans {url}")
            return []

        # Extraire tous les paragraphes et h6
        elements = post_excerpt.find_all(['p', 'h6'])

        current_invocation = {}

        for elem in elements:
            text = self.clean_text(elem.get_text())

            # Ignorer les éléments vides ou qui contiennent seulement &nbsp;
            if not text or text == '':
                continue

            # Vérifier si c'est le texte arabe (h6 avec color #800000)
            if elem.name == 'h6' and elem.get('style') and 'text-align: right' in elem.get('style', ''):
                span = elem.find('span', style=lambda x: x and '#800000' in x)
                if span:
                    current_invocation['texte_arabe'] = self.clean_text(span.get_text())
                    continue

            # Si c'est un paragraphe
            if elem.name == 'p':
                # Vérifier si c'est une source (commence par des patterns connus)
                if re.match(r'^(Sahih|Al|Rapporté|Authentifié|Hadith|Muslim|Boukhâri|Ibn)', text, re.IGNORECASE):
                    current_invocation['source'] = text

                    # Si on a toutes les infos, sauvegarder l'invocation
                    if 'texte_francais' in current_invocation and 'texte_arabe' in current_invocation:
                        invocations.append({
                            'id': self.invocation_id,
                            'categorie': category,
                            'sous_categorie': subcategory,
                            'url': url,
                            **current_invocation
                        })
                        self.invocation_id += 1
                        current_invocation = {}

                # Sinon, c'est probablement le texte en français
                elif text and not text.startswith('http') and len(text) > 5:
                    # Éviter les séparateurs d'images
                    if not elem.find('img'):
                        # Si on a déjà un texte français, sauvegarder l'invocation précédente
                        if 'texte_francais' in current_invocation and 'texte_arabe' in current_invocation:
                            invocations.append({
                                'id': self.invocation_id,
                                'categorie': category,
                                'sous_categorie': subcategory,
                                'url': url,
                                **current_invocation
                            })
                            self.invocation_id += 1
                            current_invocation = {}

                        current_invocation['texte_francais'] = text

        # Sauvegarder la dernière invocation si elle existe
        if 'texte_francais' in current_invocation and 'texte_arabe' in current_invocation:
            invocations.append({
                'id': self.invocation_id,
                'categorie': category,
                'sous_categorie': subcategory,
                'url': url,
                **current_invocation
            })
            self.invocation_id += 1

        return invocations

    def scrape_all(self, delay: float = 1.0) -> List[Dict]:
        """
        Scrape toutes les invocations du site

        Args:
            delay: Délai entre chaque requête en secondes

        Returns:
            Liste de toutes les invocations
        """
        # Étape 1: Extraire tous les liens
        links = self.extract_links_from_main_page()

        if not links:
            print("Aucun lien trouvé, arrêt du scraping")
            return []

        # Étape 2: Scraper chaque page
        print(f"\nScraping de {len(links)} pages...")

        for link_info in tqdm(links, desc="Progression"):
            url = link_info['url']
            category = link_info['category']
            subcategory = link_info['subcategory']

            invocations = self.extract_invocations_from_page(url, category, subcategory)
            self.invocations.extend(invocations)

            # Respecter le serveur avec un délai entre les requêtes
            time.sleep(delay)

        print(f"\n✓ Scraping terminé: {len(self.invocations)} invocations extraites")
        return self.invocations

    def save_to_json(self, filename: str = "invocations.json", indent: int = 2):
        """
        Sauvegarde les invocations dans un fichier JSON

        Args:
            filename: Nom du fichier de sortie
            indent: Indentation du JSON (pour la lisibilité)
        """
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                'total': len(self.invocations),
                'date_extraction': time.strftime('%Y-%m-%d %H:%M:%S'),
                'invocations': self.invocations
            }, f, ensure_ascii=False, indent=indent)

        print(f"✓ Données sauvegardées dans {filename}")

    def get_statistics(self) -> Dict:
        """
        Retourne des statistiques sur les invocations collectées

        Returns:
            Dictionnaire avec les statistiques
        """
        if not self.invocations:
            return {}

        categories = {}
        for inv in self.invocations:
            cat = inv.get('categorie', 'Inconnu')
            categories[cat] = categories.get(cat, 0) + 1

        return {
            'total_invocations': len(self.invocations),
            'categories': categories,
            'nombre_categories': len(categories)
        }


def main():
    """Fonction principale"""
    print("=" * 60)
    print("Scraper d'invocations - Dar al-Athar")
    print("=" * 60)
    print()

    # Créer le scraper
    scraper = AdhkarScraper()

    # Scraper toutes les données
    scraper.scrape_all(delay=1.0)

    # Afficher les statistiques
    stats = scraper.get_statistics()
    print("\nStatistiques:")
    print(f"  Total d'invocations: {stats.get('total_invocations', 0)}")
    print(f"  Nombre de catégories: {stats.get('nombre_categories', 0)}")
    print("\nRépartition par catégorie:")
    for cat, count in stats.get('categories', {}).items():
        print(f"  - {cat}: {count} invocations")

    # Sauvegarder en JSON
    scraper.save_to_json('invocations.json')

    print("\n" + "=" * 60)
    print("Scraping terminé avec succès!")
    print("=" * 60)


if __name__ == "__main__":
    main()
