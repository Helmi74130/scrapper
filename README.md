# Scraper d'Invocations Islamiques

Script Python optimisé pour extraire les invocations (adhkars) depuis le site daralathar.fr et les structurer en JSON.

## Fonctionnalités

- Extraction automatique de tous les liens depuis la page principale
- Scraping de toutes les invocations avec:
  - Texte en français
  - Texte en arabe
  - Source/référence
  - Catégorie et sous-catégorie
- Gestion d'erreurs robuste avec retry logic
- Barre de progression pour suivre l'avancement
- Export en JSON structuré
- Statistiques détaillées

## Installation

### Prérequis

- Python 3.7 ou supérieur
- pip (gestionnaire de paquets Python)

### Installation des dépendances

```bash
pip install -r requirements.txt
```

## Utilisation

### Exécution basique

```bash
python scraper.py
```

### Utilisation avancée

Vous pouvez aussi utiliser le scraper comme module:

```python
from scraper import AdhkarScraper

# Créer une instance du scraper
scraper = AdhkarScraper()

# Scraper toutes les données (avec délai de 1 seconde entre chaque requête)
scraper.scrape_all(delay=1.0)

# Obtenir les statistiques
stats = scraper.get_statistics()
print(stats)

# Sauvegarder en JSON
scraper.save_to_json('mes_invocations.json')
```

## Structure du JSON de sortie

Le fichier `invocations.json` généré a la structure suivante:

```json
{
  "total": 150,
  "date_extraction": "2025-10-28 10:30:45",
  "invocations": [
    {
      "id": 1,
      "categorie": "Chapitre 1: Les invocations du sommeil",
      "sous_categorie": "Avant de se coucher",
      "url": "https://www.daralathar.fr/sahih_al_adhkars/p4266/",
      "texte_francais": "Au nom d'Allah.",
      "texte_arabe": "بسمِ الله",
      "source": "Al Irwâ n°50"
    }
  ]
}
```

## Options de configuration

Dans le code, vous pouvez modifier:

- **Délai entre requêtes** (`delay`): Temps d'attente entre chaque page (défaut: 1.0 seconde)
- **Nombre de tentatives** (`max_retries`): Nombre de tentatives en cas d'erreur (défaut: 3)
- **Indentation JSON** (`indent`): Niveau d'indentation du fichier JSON (défaut: 2)

## Fonctionnement

1. **Extraction des liens**: Le script parcourt la page principale et extrait tous les liens vers les pages d'invocations
2. **Scraping de chaque page**: Pour chaque lien, le script récupère les invocations avec leur texte français, arabe et source
3. **Structuration des données**: Chaque invocation est associée à sa catégorie et sous-catégorie
4. **Export JSON**: Les données sont sauvegardées dans un fichier JSON bien structuré

## Gestion des erreurs

Le script inclut:
- **Retry logic**: En cas d'erreur réseau, le script réessaye automatiquement (jusqu'à 3 fois)
- **Exponential backoff**: Le délai entre les tentatives augmente exponentiellement (2s, 4s, 8s)
- **Timeout**: Chaque requête a un timeout de 10 secondes
- **Validation**: Les données extraites sont nettoyées et validées

## Performance

- Utilise `requests.Session()` pour réutiliser les connexions HTTP
- Délai configurable entre les requêtes pour respecter le serveur
- Parser HTML optimisé avec lxml
- Barre de progression pour suivre l'avancement

## Exemples d'utilisation

### Scraper seulement certaines pages

```python
from scraper import AdhkarScraper

scraper = AdhkarScraper()
links = scraper.extract_links_from_main_page()

# Scraper seulement les 5 premières pages
for link in links[:5]:
    invocations = scraper.extract_invocations_from_page(
        link['url'],
        link['category'],
        link['subcategory']
    )
    scraper.invocations.extend(invocations)

scraper.save_to_json('sample.json')
```

### Modifier le délai entre requêtes

```python
from scraper import AdhkarScraper

scraper = AdhkarScraper()
# Délai de 2 secondes entre chaque requête
scraper.scrape_all(delay=2.0)
scraper.save_to_json()
```

## Licence

Ce script est fourni à des fins éducatives et personnelles.

## Notes

- Le script respecte le serveur avec un délai entre les requêtes
- Les données sont extraites depuis un site public
- L'encodage UTF-8 est utilisé pour préserver les caractères arabes
