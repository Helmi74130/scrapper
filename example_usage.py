#!/usr/bin/env python3
"""
Exemples d'utilisation du scraper d'invocations
"""

from scraper import AdhkarScraper


def example_basic():
    """Exemple basique: scraper toutes les invocations"""
    print("=== Exemple 1: Scraping complet ===\n")

    scraper = AdhkarScraper()
    scraper.scrape_all(delay=1.0)
    scraper.save_to_json('invocations_complet.json')

    stats = scraper.get_statistics()
    print(f"\nTotal: {stats['total_invocations']} invocations")


def example_sample():
    """Exemple: scraper seulement quelques pages pour tester"""
    print("\n=== Exemple 2: Scraping d'un échantillon ===\n")

    scraper = AdhkarScraper()

    # Récupérer les liens
    links = scraper.extract_links_from_main_page()

    # Scraper seulement les 3 premières pages
    print(f"Scraping de {min(3, len(links))} pages sur {len(links)}...")

    for link in links[:3]:
        invocations = scraper.extract_invocations_from_page(
            link['url'],
            link['category'],
            link['subcategory']
        )
        scraper.invocations.extend(invocations)
        print(f"  - {link['subcategory']}: {len(invocations)} invocations")

    scraper.save_to_json('invocations_sample.json')
    print(f"\nTotal: {len(scraper.invocations)} invocations extraites")


def example_by_category():
    """Exemple: scraper par catégorie"""
    print("\n=== Exemple 3: Scraping par catégorie ===\n")

    scraper = AdhkarScraper()

    # Récupérer les liens
    links = scraper.extract_links_from_main_page()

    # Filtrer pour une catégorie spécifique
    target_category = "Chapitre 1: Les invocations du sommeil"

    filtered_links = [
        link for link in links
        if link['category'] == target_category
    ]

    print(f"Scraping de la catégorie: {target_category}")
    print(f"Nombre de pages: {len(filtered_links)}\n")

    for link in filtered_links:
        invocations = scraper.extract_invocations_from_page(
            link['url'],
            link['category'],
            link['subcategory']
        )
        scraper.invocations.extend(invocations)
        print(f"  - {link['subcategory']}: {len(invocations)} invocations")

    scraper.save_to_json('invocations_sommeil.json')
    print(f"\nTotal: {len(scraper.invocations)} invocations extraites")


def example_custom_delay():
    """Exemple: utiliser un délai personnalisé"""
    print("\n=== Exemple 4: Délai personnalisé ===\n")

    scraper = AdhkarScraper()

    # Utiliser un délai de 0.5 secondes (plus rapide)
    print("Scraping avec délai de 0.5s entre chaque page...")
    scraper.scrape_all(delay=0.5)

    scraper.save_to_json('invocations_fast.json')


if __name__ == "__main__":
    import sys

    examples = {
        '1': ('Scraping complet', example_basic),
        '2': ('Échantillon (3 pages)', example_sample),
        '3': ('Par catégorie', example_by_category),
        '4': ('Délai personnalisé', example_custom_delay),
    }

    if len(sys.argv) > 1:
        choice = sys.argv[1]
        if choice in examples:
            examples[choice][1]()
        else:
            print(f"Exemple {choice} non trouvé")
    else:
        print("Exemples d'utilisation du scraper")
        print("=" * 50)
        print("\nUsage: python example_usage.py <numéro>\n")
        print("Exemples disponibles:")
        for key, (desc, _) in examples.items():
            print(f"  {key}. {desc}")
        print("\nExemple: python example_usage.py 2")
        print("\nPour exécuter tous les exemples, lancez simplement:")
        print("  python scraper.py")
