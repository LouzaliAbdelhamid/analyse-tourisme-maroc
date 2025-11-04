import streamlit as st
from pymongo import MongoClient
from collections import Counter
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import folium
from streamlit_folium import folium_static

# Connexion MongoDB
client = MongoClient("mongodb://localhost:27017/")
collection = client["tourisme"]["tourismeBERT"]

THEMES = [
    "accommodation", "health", "security", "culture", "environment", "education", "transport",
    "food", "sports", "economy", "religion", "history", "nature", "technology",
    "politics", "immigration", "shopping"
]

COORDS = {
    "agadir": (30.4278, -9.5981), "al hoceima": (35.2517, -3.9372), "azrou": (33.4361, -5.2211),
    "ben guerir": (32.2333, -7.9500), "beni mellal": (32.3373, -6.3498), "berkane": (34.9167, -2.3167),
    "berrechid": (33.2655, -7.5873), "bouskoura": (33.4500, -7.6500), "casablanca": (33.5731, -7.5898),
    "chefchaouen": (35.1718, -5.2697), "dakhla": (23.6848, -15.9570), "el hajeb": (33.7000, -5.3700),
    "el jadida": (33.2333, -8.5000), "errachidia": (31.9310, -4.4246), "essaouira": (31.5085, -9.7595),
    "fes": (34.0331, -5.0000), "guelmim": (28.9870, -10.0574), "guercif": (34.2333, -3.3667),
    "kenitra": (34.2610, -6.5802), "khemisset": (33.8167, -6.0667), "khouribga": (32.8804, -6.9063),
    "laayoune": (27.1536, -13.2033), "marrakech": (31.6295, -7.9811), "meknes": (33.8950, -5.5547),
    "mohammedia": (33.6861, -7.3829), "nador": (35.1667, -2.9333), "oujda": (34.6833, -1.9167),
    "rabat": (34.0209, -6.8416), "sale": (34.0536, -6.7985), "safi": (32.3008, -9.2372),
    "settat": (33.0016, -7.6166), "tanger": (35.7595, -5.8339), "temara": (33.9333, -6.9167),
    "tetouan": (35.5714, -5.3676)
}

def build_counters():
    v_all, v_pos, v_neg, th_cnt = Counter(), Counter(), Counter(), Counter()
    cursor = collection.find({"ville_normalisee": {"$exists": True}})
    for doc in cursor:
        sent = doc.get("sentiment")
        for ville in doc["ville_normalisee"]:
            v = ville.lower()
            v_all[v] += 1
            if sent == "positif":
                v_pos[v] += 1
            elif sent == "negatif":
                v_neg[v] += 1
        for th, sc in doc.get("themes", {}).items():
            if sc > 0.3:
                th_cnt[th] += 1
    return v_all, v_pos, v_neg, th_cnt

V_ALL, V_POS, V_NEG, TH_CNT = build_counters()

def tab_stats():
    st.header("📊 Statistiques globales")
    st.metric("Documents", collection.estimated_document_count())
    st.metric("Documents avec villes", collection.count_documents({"ville_normalisee": {"$exists": True}}))
    st.metric("Documents avec thématiques", collection.count_documents({"themes": {"$exists": True}}))

    st.subheader("🏙️ Top villes (mentions)")
    st.bar_chart(pd.Series(dict(V_ALL.most_common(10))))

    st.subheader("😊 Top villes positives")
    st.bar_chart(pd.Series(dict(V_POS.most_common(10))))

    st.subheader("☹️ Top villes négatives")
    st.bar_chart(pd.Series(dict(V_NEG.most_common(10))))

    st.subheader("🔖 Thématiques fréquentes")
    st.bar_chart(pd.Series(dict(TH_CNT.most_common(10))))

    st.markdown("---")
    st.subheader("📈 Analyse personnalisée")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        sent = st.selectbox("Sentiment", ["tous", "positif", "negatif", "neutre"], key="stat_sent")
    with c2:
        theme = st.selectbox("Thématique", ["tous"] + THEMES, key="stat_theme")
    with c3:
        score_min = st.slider("Score thématique min", 0.0, 1.0, 0.3, 0.05, key="stat_score")
    with c4:
        topn = st.number_input("Top N", 3, 30, 10, key="stat_topn")

    if st.button("Analyser", key="stat_btn"):
        query = {"ville_normalisee": {"$exists": True}}
        if sent != "tous":
            query["sentiment"] = sent
        if theme != "tous":
            query[f"themes.{theme}"] = {"$gte": score_min}

        counter = Counter()
        for d in collection.find(query):
            for v in d.get("ville_normalisee", []):
                counter[v.lower()] += 1

        ordered = sorted(counter.items(), key=lambda x: x[1], reverse=True)[:int(topn)]
        df = pd.DataFrame(ordered, columns=["Ville", "Mentions"]).set_index("Ville")
        st.bar_chart(df)

def tab_wordcloud():
    st.header("☁️ Nuage de mots")
    sent = st.selectbox("Sentiment", ["tous", "positif", "negatif", "neutre"], key="wc_sent")
    theme = st.selectbox("Thématique", ["tous"] + THEMES, key="wc_theme")
    score_disabled = (theme == "tous")
    score_min = st.slider("Score thématique min", 0.0, 1.0, 0.3, 0.05, key="wc_score", disabled=score_disabled)

    if st.button("Générer", key="wc_btn"):
        query = {}
        if sent != "tous":
            query["sentiment"] = sent
        if theme != "tous":
            query[f"themes.{theme}"] = {"$gte": score_min}

        text = " ".join(d.get("clean_text", "") for d in collection.find(query))
        if text.strip():
            wc = WordCloud(width=900, height=400, background_color="white").generate(text)
            fig, ax = plt.subplots()
            ax.imshow(wc, interpolation="bilinear")
            ax.axis("off")
            st.pyplot(fig)
        else:
            st.warning("Aucun texte pour ces filtres.")

def tab_map():
    st.header("🗺️ Carte des villes")
    with st.form("map_form"):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            cb_sent = st.checkbox("Filtrer sentiment", key="map_cb_sent")
            sent = st.selectbox(
                "Sentiment", ["positif", "negatif", "neutre"],
                key="map_sent", disabled=not cb_sent
            )
        with col2:
            cb_theme = st.checkbox("Filtrer thématique", key="map_cb_theme")
            theme = st.selectbox(
                "Thématique", THEMES,
                key="map_theme_select", disabled=not cb_theme
            )
        with col3:
            score_min = st.slider(
                "Score thématique min", 0.0, 1.0, 0.3, 0.05,
                key="map_score", disabled=not cb_theme
            )
        with col4:
            topn = st.number_input("Top N villes", 5, 50, 30, key="map_topn")
        submit = st.form_submit_button("Afficher")

    if submit:
        query = {"ville_normalisee": {"$exists": True}}
        if cb_sent:
            query["sentiment"] = sent
        if cb_theme:
            query[f"themes.{theme}"] = {"$gte": score_min}

        counter = Counter()
        for d in collection.find(query):
            for v in d.get("ville_normalisee", []):
                counter[v.lower()] += 1

        ordered = sorted(counter.items(), key=lambda x: x[1], reverse=True)[:int(topn)]
        if ordered:
            m = folium.Map(location=[31.7917, -7.0926], zoom_start=5)
            for v, count in ordered:
                if v in COORDS:
                    folium.CircleMarker(
                        location=COORDS[v], radius=min(6 + count / 100, 25),
                        popup=f"{v} : {count} mentions",
                        color="#3388ff", fill=True, fill_opacity=0.7
                    ).add_to(m)
            folium_static(m, width=800, height=520)
        else:
            st.warning("Aucune ville à afficher avec ces filtres.")
def tab_recommendation():
    st.header("🎯 Système de Recommandation de Villes")
    st.markdown("Sélectionnez vos préférences thématiques pour obtenir des recommandations personnalisées de villes marocaines.")
    
    # Interface de sélection des préférences
    st.subheader("🔧 Vos Préférences")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Thématiques principales :**")
        primary_themes = st.multiselect(
            "Choisissez 2-3 thèmes qui vous intéressent le plus",
            THEMES,
            default=["culture", "nature"],
            key="primary_themes"
        )
        
        importance_primary = st.slider(
            "Importance des thèmes principaux", 
            0.5, 1.0, 0.8, 0.05, 
            key="importance_primary"
        )
    
    with col2:
        st.markdown("**Préférences additionnelles :**")
        sentiment_pref = st.radio(
            "Préférence de sentiment",
            ["Tolérant (tous sentiments)", "Plutôt positif", "Très positif"],
            key="sentiment_pref"
        )
        
        min_mentions = st.number_input(
            "Nombre minimum de mentions (popularité)", 
            1, 100, 5, 
            key="min_mentions"
        )
    
    # Bouton de recommandation
    if st.button("🔍 Obtenir mes recommandations", key="recommend_btn"):
        with st.spinner("Analyse en cours..."):
            recommendations = get_recommendations(
                primary_themes, importance_primary, 
                sentiment_pref, min_mentions
            )
        
        if recommendations:
            st.success(f"✨ Voici vos {len(recommendations)} meilleures recommandations :")
            
            # Affichage des recommandations sous forme de cartes
            for i, (ville, score, details) in enumerate(recommendations[:6]):
                with st.container():
                    col1, col2, col3 = st.columns([2, 3, 2])
                    
                    with col1:
                        st.markdown(f"### 🏆 #{i+1}")
                        st.markdown(f"**{ville.title()}**")
                        st.markdown(f"Score: {score:.2f}/10")
                    
                    with col2:
                        st.markdown("**Profil thématique :**")
                        theme_text = ", ".join([f"{t.title()}" for t in details['top_themes']])
                        st.markdown(f"🔖 {theme_text}")
                        
                        st.markdown(f"📊 {details['total_mentions']} mentions totales")
                        st.markdown(f"😊 {details['positive_ratio']:.0%} d'avis positifs")
                    
                    with col3:
                        if ville in COORDS:
                            st.markdown("📍 **Localisation**")
                            # Mini carte pour chaque ville
                            m_mini = folium.Map(
                                location=COORDS[ville], 
                                zoom_start=8,
                                width=200, 
                                height=150
                            )
                            folium.Marker(
                                location=COORDS[ville],
                                popup=ville.title(),
                                icon=folium.Icon(color='red', icon='star')
                            ).add_to(m_mini)
                            folium_static(m_mini, width=200, height=150)
                    
                    st.markdown("---")
            
            # Graphique comparatif
            st.subheader("📊 Comparaison des recommandations")
            df_reco = pd.DataFrame([
                {
                    'Ville': ville.title(),
                    'Score Global': score,
                    'Mentions': details['total_mentions'],
                    'Positivité': details['positive_ratio'] * 100
                }
                for ville, score, details in recommendations[:10]
            ])
            
            col1, col2 = st.columns(2)
            with col1:
                st.bar_chart(df_reco.set_index('Ville')['Score Global'])
            with col2:
                st.bar_chart(df_reco.set_index('Ville')['Positivité'])
        
        else:
            st.warning("Aucune recommandation trouvée avec ces critères. Essayez des filtres moins restrictifs.")

def get_recommendations(primary_themes, importance_primary, sentiment_pref, min_mentions):
    """Génère des recommandations basées sur les préférences utilisateur"""
    
    # Construction de la requête de base
    base_query = {"ville_normalisee": {"$exists": True}}
    
    # Ajout du filtre de sentiment si nécessaire
    if sentiment_pref == "Plutôt positif":
        base_query["sentiment"] = {"$in": ["positif", "neutre"]}
    elif sentiment_pref == "Très positif":
        base_query["sentiment"] = "positif"
    
    # Collecte des données pour chaque ville
    ville_data = {}
    
    cursor = collection.find(base_query)
    for doc in cursor:
        sentiment = doc.get("sentiment", "neutre")
        themes = doc.get("themes", {})
        
        for ville in doc.get("ville_normalisee", []):
            ville_lower = ville.lower()
            
            if ville_lower not in ville_data:
                ville_data[ville_lower] = {
                    'total_mentions': 0,
                    'positive_mentions': 0,
                    'theme_scores': {theme: [] for theme in THEMES},
                    'theme_counts': {theme: 0 for theme in THEMES}
                }
            
            ville_data[ville_lower]['total_mentions'] += 1
            if sentiment == "positif":
                ville_data[ville_lower]['positive_mentions'] += 1
            
            # Agrégation des scores thématiques
            for theme, score in themes.items():
                if theme in THEMES and score > 0.3:
                    ville_data[ville_lower]['theme_scores'][theme].append(score)
                    ville_data[ville_lower]['theme_counts'][theme] += 1
    
    # Calcul des scores de recommandation
    recommendations = []
    
    for ville, data in ville_data.items():
        if data['total_mentions'] < min_mentions:
            continue
        
        # Score de base (popularité et sentiment)
        popularity_score = min(data['total_mentions'] / 100, 1.0) * 2
        sentiment_score = (data['positive_mentions'] / data['total_mentions']) * 3
        
        # Score thématique basé sur les préférences
        theme_score = 0
        matched_themes = []
        
        for theme in primary_themes:
            if data['theme_counts'][theme] > 0:
                avg_theme_score = sum(data['theme_scores'][theme]) / len(data['theme_scores'][theme])
                theme_score += avg_theme_score * importance_primary
                matched_themes.append(theme)
        
        # Bonus pour les villes qui matchent plusieurs thèmes préférés
        if len(matched_themes) > 1:
            theme_score *= 1.2
        
        # Score final
        final_score = (popularity_score + sentiment_score + theme_score * 5) / 10 * 10
        
        # Préparation des détails
        top_themes = sorted(
            [(theme, data['theme_counts'][theme]) for theme in THEMES],
            key=lambda x: x[1], reverse=True
        )[:3]
        
        details = {
            'total_mentions': data['total_mentions'],
            'positive_ratio': data['positive_mentions'] / data['total_mentions'],
            'top_themes': [theme for theme, count in top_themes if count > 0],
            'matched_preferences': matched_themes
        }
        
        recommendations.append((ville, final_score, details))
    
    # Tri par score décroissant
    recommendations.sort(key=lambda x: x[1], reverse=True)
    
    return recommendations
# Main interface
st.set_page_config(page_title="Analyse villes Maroc", layout="wide")
tabs = st.tabs(["📊 Statistiques", "☁️ WordCloud", "🗺️ Carte", "🎯 Recommandations"])
with tabs[0]:
    tab_stats()
with tabs[1]:
    tab_wordcloud()
with tabs[2]:
    tab_map()
with tabs[3]:
    tab_recommendation()
