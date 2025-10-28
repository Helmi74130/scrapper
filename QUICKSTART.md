# Guide de Démarrage Rapide

## Installation en 3 étapes

### 1. Cloner le projet (si nécessaire)

```bash
git clone <url-du-repo>
cd scrapper
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Lancer le scraper

```bash
python scraper.py
```

Et c'est tout ! Le fichier `invocations.json` sera créé avec toutes les invocations.

## Ce que fait le script

1. Visite la page principale: https://www.daralathar.fr/sahih-al-adhkars/
2. Extrait tous les liens vers les pages d'invocations
3. Visite chaque page et extrait:
   - Le texte en français
   - Le texte en arabe
   - La source/référence
   - La catégorie et sous-catégorie
4. Sauvegarde tout dans `invocations.json`

## Résultat attendu

Vous obtiendrez un fichier JSON structuré comme ceci:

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
    },
    ...
  ]
}
```

## Options avancées

### Tester avec seulement quelques pages

```bash
python example_usage.py 2
```

### Scraper une catégorie spécifique

```bash
python example_usage.py 3
```

### Modifier le délai entre les requêtes

Éditez `scraper.py` et changez la ligne:

```python
scraper.scrape_all(delay=1.0)  # Changez 1.0 à 2.0 pour un délai de 2 secondes
```

## Temps d'exécution estimé

- Avec ~150 invocations et un délai de 1 seconde: environ 3-5 minutes
- Le script affiche une barre de progression pour suivre l'avancement

## Problèmes courants

### Erreur: "Module not found"

**Solution**: Installez les dépendances avec `pip install -r requirements.txt`

### Erreur réseau

**Solution**: Le script réessaye automatiquement 3 fois avec un délai croissant

### Fichier JSON vide

**Solution**: Vérifiez que le site est accessible et que la structure HTML n'a pas changé

## Support

Pour plus de détails, consultez le [README.md](README.md) complet.
