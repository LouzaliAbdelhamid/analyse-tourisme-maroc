# Analyse du Tourisme au Maroc

Ce projet vise à **analyser la perception du tourisme au Maroc** à travers les discussions Reddit, en combinant des techniques de **scraping**, **traitement du langage naturel (NLP)** et **visualisation interactive**.

---

## 🧭 Objectifs du projet

* Collecter des données Reddit liées au tourisme marocain.
* Nettoyer, filtrer et structurer les commentaires en plusieurs étapes.
* Détecter automatiquement les **villes marocaines mentionnées** (directement ou par héritage).
* Identifier les **sentiments** et **thématiques** associés à chaque commentaire.
* Fournir une **interface interactive** d’exploration et de **recommandation de villes**.

---

## 🧱 Architecture du projet

```
├── ScrappingReddit.py             # Scraping Reddit via PRAW et stockage MongoDB
├── NettoyageLocal.ipynb           # Nettoyage linguistique et lemmatisation
├── DetectionVilleSansFuzzy.ipynb  # Détection directe des villes (exact match)
├── DetectionVilleHéritée.ipynb    # Détection héritée via relations parent-enfant
├── AnalyseSentiment.ipynb         # Analyse de sentiment avec DistilBERT
├── AnalyseThématique.ipynb        # Classification thématique via BART-MNLI
├── AppInteractiveMiniProjetTweets.py  # Application Streamlit interactive
├── villes_marocaines_variantes.json   # Dictionnaire de variantes des noms de villes
└── dataset_nettoye.json (optionnel)   # Données nettoyées prêtes à l'analyse
```

---

## ⚙️ Pipeline global

1. **Scraping Reddit**

   * Utilise l’API PRAW avec une liste de sous-reddits et de mots-clés liés au Maroc.
   * Stocke les commentaires dans une base MongoDB locale.
   * Langues conservées : *anglais* et *français*.

2. **Nettoyage linguistique**

   * Suppression des URLs, emojis, chiffres, accents, ponctuations.
   * Lemmatisation avec SpaCy (FR & EN).
   * Ajout d’un champ `clean_text` à chaque document.

3. **Détection des villes marocaines**

   * **Directe** : recherche exacte de variantes depuis `villes_marocaines_variantes.json`.
   * **Héritée** : propagation de la ville d’un commentaire parent vers ses réponses.

4. **Analyse du sentiment**

   * Modèle utilisé : `distilbert-base-uncased-finetuned-sst-2-english`.
   * Résultat : champ `sentiment` ∈ {positif, négatif}, et score de polarité.

5. **Classification thématique**

   * Modèle : `facebook/bart-large-mnli`.
   * Multi-label (jusqu’à 16 thèmes comme culture, nature, sécurité, etc.).
   * Score par thème stocké dans le champ `themes`.

6. **Application Streamlit**

   * Interface interactive de visualisation :

     * Statistiques globales, nuages de mots, cartes géographiques.
     * Système de recommandation de villes basé sur les préférences thématiques.

---

## 🚀 Lancer le projet

### 1. Pré-requis

* Python ≥ 3.9
* MongoDB en local
* Modèles HuggingFace (BERT & BART)
* Paquets requis :


  pip install praw spacy transformers pymongo tqdm nltk streamlit wordcloud folium
  python -m spacy download en_core_web_sm
  python -m spacy download fr_core_news_sm
  

### 2. Variables d’environnement

Créer un fichier `.env` (ou exporter via terminal) :


export REDDIT_CLIENT_ID="..."
export REDDIT_CLIENT_SECRET="..."
export REDDIT_USER_AGENT="..."


### 3. Étapes d’exécution


python ScrappingReddit.py
python NettoyageLocal.ipynb
python DetectionVilleSansFuzzy.ipynb
python DetectionVilleHéritée.ipynb
python AnalyseSentiment.ipynb
python AnalyseThématique.ipynb
streamlit run AppInteractiveMiniProjetTweets.py


---

## 🌍 Résultats

### 🧩 Application Streamlit

L’application interactive offre plusieurs onglets :

* **Statistiques globales** : top villes, polarités, thèmes.
* **Nuage de mots** : visualisation textuelle filtrable.
* **Carte des villes** : mentions par ville, sentiment ou thématique.
* **Recommandations** : suggestion de villes selon vos préférences culturelles et thématiques.



---

## 📦 Données disponibles

* **`villes_marocaines_variantes.json`** : dictionnaire de variantes orthographiques et linguistiques.
* *(Optionnel)* **dataset nettoyé (`dataset_nettoye.json`)** : peut être partagé pour éviter de relancer le scraping.

---

## 📊 Technologies

* **Python** (NLP, Data Processing)
* **MongoDB** (Stockage NoSQL)
* **HuggingFace Transformers** (BERT, BART)
* **Streamlit** (Tableau de bord interactif)
* **Folium** (Cartes géographiques)

---

## 👤 Auteur

Projet réalisé par *Louzali Abdelhamid*
Dans le cadre d’un projet universitaire sur l’analyse de sentiment appliquée au **tourisme intelligent** au Maroc.
