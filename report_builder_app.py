import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import json

# Configuration de la page
st.set_page_config(
    page_title="Report Builder TRACK/LIVE  Globo Afrique",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé avec couleurs SOCOCIM
st.markdown("""
<style>
    /* Couleurs SOCOCIM */
    :root {
        --sococim-orange: #324154;
        --sococim-green: #1bc29e;
    }
    
    /* Header personnalisé */
    .main-header {
        background: linear-gradient(135deg, #fc6b03 0%, #e85d00 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: bold;
    }
    
    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    
    /* Cartes de statistiques */
    .stat-card {
        background: linear-gradient(135deg, var(--color-start) 0%, var(--color-end) 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .stat-value {
        font-size: 2.5rem;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    
    .stat-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    
    /* Cartes de rapports */
    .report-card {
        border: 2px solid #e5e7eb;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 0.5rem 0;
        cursor: pointer;
        transition: all 0.3s;
        background: white;
    }
    
    .report-card:hover {
        border-color: #fc6b03;
        box-shadow: 0 4px 12px rgba(252, 107, 3, 0.1);
        transform: translateY(-2px);
    }
    
    .report-card.selected {
        border-color: #fc6b03;
        background: #fff5f0;
        box-shadow: 0 0 0 3px rgba(252, 107, 3, 0.1);
    }
    
    .report-icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
    }
    
    .report-title {
        font-size: 1.2rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    
    .report-objective {
        color: #6b7280;
        font-size: 0.9rem;
        margin-bottom: 1rem;
    }
    
    .report-info {
        font-size: 0.85rem;
        color: #6b7280;
    }
    
    /* Badges */
    .badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 500;
        margin: 0.25rem;
    }
    
    .badge-orange {
        background: #fff5f0;
        color: #fc6b03;
    }
    
    .badge-green {
        background: #f0fdf4;
        color: #1bc29e;
    }
    
    .badge-gray {
        background: #f3f4f6;
        color: #6b7280;
    }
    
    /* Sections de colonnes */
    .column-category {
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        background: white;
    }
    
    .category-header {
        font-weight: bold;
        margin-bottom: 0.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    /* Panneau d'actions */
    .action-panel {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background: white;
        padding: 1rem 2rem;
        box-shadow: 0 -4px 6px rgba(0,0,0,0.1);
        z-index: 999;
    }
    
    /* Boutons personnalisés */
    .stButton>button {
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.3s;
    }
    
    /* Cacher le padding du bas pour le panneau fixe */
    .main .block-container {
        padding-bottom: 5rem;
    }
    
    /* Style des checkboxes */
    .stCheckbox {
        padding: 0.5rem;
        border-radius: 6px;
    }
    
    .stCheckbox:hover {
        background: #f9fafb;
    }
</style>
""", unsafe_allow_html=True)

# Initialisation de session_state
if 'selected_report' not in st.session_state:
    st.session_state.selected_report = None
if 'selected_columns' not in st.session_state:
    st.session_state.selected_columns = []
if 'report_name' not in st.session_state:
    st.session_state.report_name = ""
if 'show_preview' not in st.session_state:
    st.session_state.show_preview = False

# Données des 8 rapports consolidés
PREDEFINED_REPORTS = [
    {
        "id": 1,
        "name": "Tableau de Bord Unifié",
        "icon": "📊",
        "color": "#fc6b03",
        "objective": "Vue temps réel de la flotte",
        "users": "Gestionnaires",
        "frequency": "En continu",
        "replaces": ["Tableau de bord moteur", "Utilisation flotte", "Température en direct"],
        "columns": ["Véhicule", "Statut", "Position", "Vitesse", "Température", "Conducteur", "Dernière activité"]
    },
    {
        "id": 2,
        "name": "Analyse de Trajets",
        "icon": "🗺️",
        "color": "#1bc29e",
        "objective": "Historique complet déplacements",
        "users": "Gestionnaires",
        "frequency": "À la demande",
        "replaces": ["Voyages", "Itinéraires", "Visites", "Analyse géographique", "Voyages héritage"],
        "columns": ["Véhicule", "Départ", "Arrivée", "Distance", "Durée", "Arrêts", "Itinéraire"]
    },
    {
        "id": 3,
        "name": "Performance Véhicules",
        "icon": "📈",
        "color": "#2563eb",
        "objective": "Consommation et utilisation",
        "users": "Gestionnaires",
        "frequency": "Quotidien/Hebdo",
        "replaces": ["Consommation carburant", "Statistiques moteur", "Ralenti", "Productivité"],
        "columns": ["Véhicule", "Carburant (L)", "Conso moy.", "Distance", "Temps ralenti", "Efficacité"]
    },
    {
        "id": 4,
        "name": "Conduite & Sécurité",
        "icon": "🛡️",
        "color": "#dc2626",
        "objective": "Comportement routier",
        "users": "Gestionnaires/Sécurité",
        "frequency": "Hebdo/Mensuel",
        "replaces": ["Excès vitesse", "Durées vitesse", "Événements conduite", "Incidents"],
        "columns": ["Véhicule", "Excès vitesse", "Freinages brusques", "Accélérations", "Score", "Incidents"]
    },
    {
        "id": 5,
        "name": "Maintenance & Diagnostic",
        "icon": "🔧",
        "color": "#f59e0b",
        "objective": "Santé véhicules",
        "users": "Gestionnaires/Atelier",
        "frequency": "Hebdo",
        "replaces": ["Codes panne", "Maintenance programmée", "Enregistrement Taureau", "Alertes"],
        "columns": ["Véhicule", "Codes erreur", "Km depuis maint.", "Prochaine maint.", "Statut", "Actions"]
    },
    {
        "id": 6,
        "name": "Rapports Quotidiens",
        "icon": "⏰",
        "color": "#8b5cf6",
        "objective": "Synthèse journalière",
        "users": "Gestionnaires",
        "frequency": "Quotidien auto",
        "replaces": ["Résumé quotidien", "24h détaillé", "Compteurs quotidiens"],
        "columns": ["Véhicule", "Distance jour", "Durée utilisation", "Carburant", "Arrêts", "Alertes"]
    },
    {
        "id": 7,
        "name": "Résumé Exécutif",
        "icon": "📄",
        "color": "#06b6d4",
        "objective": "KPIs essentiels",
        "users": "Clients",
        "frequency": "Mensuel",
        "replaces": ["Multiple (vue simplifiée)"],
        "columns": ["KPI", "Valeur actuelle", "Objectif", "Évolution", "Tendance"]
    },
    {
        "id": 8,
        "name": "Historique Activités",
        "icon": "📋",
        "color": "#14b8a6",
        "objective": "Journal de bord",
        "users": "Clients",
        "frequency": "À la demande",
        "replaces": ["Détails événements", "Résumé quotidien (simplifié)"],
        "columns": ["Date/Heure", "Véhicule", "Événement", "Position", "Détails"]
    }
]

# Bibliothèque de colonnes
COLUMN_LIBRARY = {
    "IDENTIFICATION": [
        "Véhicule (nom/immatriculation)",
        "Conducteur",
        "Immatriculation",
        "Modèle véhicule",
        "Type véhicule",
        "Numéro de série tracker",
        "Groupe/Département"
    ],
    "TRAJETS": [
        "Date/Heure départ",
        "Date/Heure arrivée",
        "Adresse départ",
        "Adresse arrivée",
        "Coordonnées GPS départ",
        "Coordonnées GPS arrivée",
        "Distance parcourue (km)",
        "Durée trajet (hh:mm)",
        "Durée arrêts",
        "Nombre d'arrêts",
        "Itinéraire (carte)"
    ],
    "CONSOMMATION": [
        "Carburant utilisé (L)",
        "Consommation moyenne (L/100km)",
        "Coût carburant estimé",
        "Prix au litre",
        "Temps de ralenti (hh:mm)",
        "Carburant ralenti (L)",
        "% Carburant gaspillé",
        "Recharges carburant (nb)",
        "Litres rechargés"
    ],
    "PERFORMANCE": [
        "Vitesse moyenne (km/h)",
        "Vitesse maximale (km/h)",
        "Temps moteur allumé",
        "Temps en mouvement",
        "Temps à l'arrêt moteur ON",
        "% Temps productif",
        "Km par heure moteur",
        "Efficacité véhicule (score)"
    ],
    "SÉCURITÉ": [
        "Nombre excès de vitesse",
        "Durée totale excès vitesse",
        "Vitesse max enregistrée",
        "Écart vs limite autorisée",
        "Freinages brusques (nb)",
        "Accélérations brusques (nb)",
        "Virages serrés (nb)",
        "Incidents totaux",
        "Score de conduite (/100)",
        "Niveau de risque"
    ],
    "MAINTENANCE": [
        "Km depuis dernière maintenance",
        "Km jusqu'à prochaine maintenance",
        "Jours depuis maintenance",
        "Codes erreur ECU",
        "Description erreur",
        "Date détection erreur",
        "Statut maintenance",
        "Type intervention requise",
        "Historique pannes"
    ],
    "GÉOLOCALISATION": [
        "Zones visitées (liste)",
        "Temps par zone",
        "Nombre de zones",
        "Géorepères traversés",
        "Entrées/Sorties de zones",
        "Distance hors zones autorisées",
        "Alertes géographiques"
    ],
    "ALERTES": [
        "Type d'alerte",
        "Source d'alerte",
        "Raison/Motif",
        "Date/Heure déclenchement",
        "Durée de l'alerte",
        "Statut (active/résolue)",
        "Actions prises"
    ]
}

# Modèles rapides
QUICK_TEMPLATES = [
    {
        "name": "Suivi Quotidien Basique",
        "type": "QUOTIDIEN",
        "categories": ["IDENTIFICATION", "TRAJETS", "CONSOMMATION"]
    },
    {
        "name": "Contrôle Conso Journalière",
        "type": "QUOTIDIEN",
        "categories": ["IDENTIFICATION", "CONSOMMATION", "PERFORMANCE"]
    },
    {
        "name": "Alertes Sécurité du Jour",
        "type": "QUOTIDIEN",
        "categories": ["IDENTIFICATION", "SÉCURITÉ", "ALERTES"]
    },
    {
        "name": "Revue Hebdo Flotte",
        "type": "HEBDO",
        "categories": ["IDENTIFICATION", "PERFORMANCE", "MAINTENANCE"]
    },
    {
        "name": "Benchmark Véhicules",
        "type": "HEBDO",
        "categories": ["IDENTIFICATION", "PERFORMANCE", "SÉCURITÉ"]
    },
    {
        "name": "Rapport de Gestion",
        "type": "MENSUEL",
        "categories": ["IDENTIFICATION", "TRAJETS", "CONSOMMATION", "PERFORMANCE"]
    },
    {
        "name": "Refacturation",
        "type": "MENSUEL",
        "categories": ["IDENTIFICATION", "TRAJETS", "CONSOMMATION"]
    },
    {
        "name": "Audit Interne/Externe",
        "type": "SPÉCIAL",
        "categories": list(COLUMN_LIBRARY.keys())
    }
]

# Header
st.markdown("""
<div class="main-header">
    <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
            <h1>📊 Report Builder TRACK/LIVE</h1>
            <p>Système de création de rapports consolidés</p>
        </div>
        <div style="text-align: right;">
            <div style="font-weight: bold; font-size: 1.1rem;">Globo Afrique</div>
            <div style="opacity: 0.9;">Gestion de Flotte</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Statistiques en haut
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="stat-card" style="--color-start: #2563eb; --color-end: #1d4ed8;">
        <div style="font-size: 1.5rem;">📄</div>
        <div class="stat-value">8</div>
        <div class="stat-label">Rapports Consolidés</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="stat-card" style="--color-start: #6b7280; --color-end: #4b5563;">
        <div style="font-size: 1.5rem;">⚠️</div>
        <div class="stat-value">30+</div>
        <div class="stat-label">Anciens Rapports</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="stat-card" style="--color-start: #10b981; --color-end: #059669;">
        <div style="font-size: 1.5rem;">📉</div>
        <div class="stat-value">70%</div>
        <div class="stat-label">Réduction</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="stat-card" style="--color-start: #8b5cf6; --color-end: #7c3aed;">
        <div style="font-size: 1.5rem;">⚙️</div>
        <div class="stat-value">84</div>
        <div class="stat-label">Colonnes Disponibles</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Tabs principaux
tab1, tab2 = st.tabs(["📄 8 Rapports Pré-configurés", "➕ Créer Rapport Personnalisé"])

# ============================================
# TAB 1: RAPPORTS PRÉ-CONFIGURÉS
# ============================================
with tab1:
    st.markdown("### Sélectionnez un rapport pré-configuré")
    
    # Afficher les rapports en grille 2x4
    for row in range(4):
        cols = st.columns(2)
        for col_idx in range(2):
            report_idx = row * 2 + col_idx
            if report_idx < len(PREDEFINED_REPORTS):
                report = PREDEFINED_REPORTS[report_idx]
                
                with cols[col_idx]:
                    # Créer une carte cliquable
                    is_selected = st.session_state.selected_report and st.session_state.selected_report['id'] == report['id']
                    
                    card_class = "report-card selected" if is_selected else "report-card"
                    
                    st.markdown(f"""
                    <div class="{card_class}" style="border-left: 4px solid {report['color']};">
                        <div class="report-icon">{report['icon']}</div>
                        <div class="report-title">{report['name']}</div>
                        <div class="report-objective">{report['objective']}</div>
                        <div class="report-info">
                            <div style="margin: 0.5rem 0;">
                                <strong>👥 Utilisateurs:</strong> {report['users']}
                            </div>
                            <div style="margin: 0.5rem 0;">
                                <strong>⏰ Fréquence:</strong> {report['frequency']}
                            </div>
                            <div style="margin: 0.5rem 0;">
                                <strong>🔄 Remplace:</strong> {len(report['replaces'])} rapport(s)
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Bouton de sélection
                    if st.button(
                        "✓ Sélectionner" if not is_selected else "✓ Sélectionné",
                        key=f"select_report_{report['id']}",
                        type="primary" if not is_selected else "secondary",
                        use_container_width=True
                    ):
                        st.session_state.selected_report = report
                        st.session_state.selected_columns = report['columns']
                        st.rerun()
                    
                    # Afficher les rapports remplacés
                    if is_selected:
                        with st.expander("📋 Détails des rapports remplacés"):
                            for old_report in report['replaces']:
                                st.markdown(f"- {old_report}")

# ============================================
# TAB 2: CRÉER RAPPORT PERSONNALISÉ
# ============================================
with tab2:
    # Modèles rapides
    st.markdown("### 🚀 Modèles Rapides")
    template_cols = st.columns(4)
    
    for idx, template in enumerate(QUICK_TEMPLATES):
        with template_cols[idx % 4]:
            if st.button(
                f"**{template['name']}**\n\n_{template['type']}_",
                key=f"template_{idx}",
                use_container_width=True
            ):
                st.session_state.report_name = template['name']
                # Appliquer les colonnes du template
                selected = []
                for cat in template['categories']:
                    selected.extend(COLUMN_LIBRARY[cat])
                st.session_state.selected_columns = selected
                st.rerun()
    
    st.markdown("---")
    
    # Configuration en colonnes
    config_col, library_col = st.columns([1, 2])
    
    with config_col:
        st.markdown("### ⚙️ Paramètres du Rapport")
        
        # Nom du rapport
        report_name = st.text_input(
            "Nom du Rapport",
            value=st.session_state.report_name,
            placeholder="Ex: Rapport Hebdomadaire Conso",
            key="report_name_input"
        )
        st.session_state.report_name = report_name
        
        # Fréquence
        frequency = st.selectbox(
            "Fréquence",
            ["Manuel (À la demande)", "Quotidien (Auto)", "Hebdomadaire", "Mensuel", "Temps réel"],
            key="frequency_select"
        )
        
        # Période
        st.markdown("**Période**")
        date_col1, date_col2 = st.columns(2)
        with date_col1:
            start_date = st.date_input("Début", datetime.now() - timedelta(days=7))
        with date_col2:
            end_date = st.date_input("Fin", datetime.now())
        
        # Véhicules
        st.markdown("**Véhicules**")
        vehicle_search = st.text_input("🔍 Rechercher véhicules...", key="vehicle_search")
        vehicle_filter = st.multiselect(
            "Sélection",
            ["Tous les véhicules", "TD SAB WT09 AA066DA", "TD SAB LV AA 42B CB", "TRANSAT EXT AA59BC"],
            default=["Tous les véhicules"]
        )
        
        # Résumé
        st.markdown("---")
        st.markdown("### 📊 Résumé")
        
        # Calculer les catégories actives
        active_categories = 0
        for cat, cols in COLUMN_LIBRARY.items():
            if any(col in st.session_state.selected_columns for col in cols):
                active_categories += 1
        
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #1bc29e 0%, #17a085 100%); 
                    padding: 1.5rem; border-radius: 10px; color: white;">
            <div style="display: flex; justify-content: space-between; margin-bottom: 1rem;">
                <span>Colonnes sélectionnées</span>
                <span style="font-size: 2rem; font-weight: bold;">{len(st.session_state.selected_columns)}</span>
            </div>
            <div style="display: flex; justify-content: space-between; margin-bottom: 1rem;">
                <span>Catégories actives</span>
                <span style="font-size: 2rem; font-weight: bold;">{active_categories}</span>
            </div>
            <div style="border-top: 1px solid rgba(255,255,255,0.3); padding-top: 1rem; margin-top: 1rem;">
                <div style="margin-bottom: 0.5rem; opacity: 0.9;">Statut</div>
                <div style="font-weight: bold;">
                    {"⚠️ Aucune colonne" if len(st.session_state.selected_columns) == 0 else
                     "✓ Configuration minimale" if len(st.session_state.selected_columns) < 5 else
                     "✓ Rapport prêt"}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with library_col:
        st.markdown(f"### 📚 Bibliothèque de Colonnes ({len(st.session_state.selected_columns)} sélectionnées)")
        
        # Barre de recherche
        column_search = st.text_input("🔍 Rechercher dans les colonnes...", key="column_search")
        
        # Afficher les catégories avec accordéons
        for category, columns in COLUMN_LIBRARY.items():
            # Calculer le nombre de colonnes sélectionnées dans cette catégorie
            selected_in_cat = sum(1 for col in columns if col in st.session_state.selected_columns)
            
            with st.expander(
                f"**{category}** - {selected_in_cat}/{len(columns)} sélectionnées",
                expanded=(selected_in_cat > 0)
            ):
                # Bouton tout sélectionner/désélectionner
                col_btn1, col_btn2 = st.columns([3, 1])
                with col_btn2:
                    if st.button(
                        "Tout" if selected_in_cat < len(columns) else "Rien",
                        key=f"select_all_{category}",
                        use_container_width=True
                    ):
                        if selected_in_cat < len(columns):
                            # Tout sélectionner
                            for col in columns:
                                if col not in st.session_state.selected_columns:
                                    st.session_state.selected_columns.append(col)
                        else:
                            # Tout désélectionner
                            st.session_state.selected_columns = [
                                c for c in st.session_state.selected_columns if c not in columns
                            ]
                        st.rerun()
                
                # Filtrer les colonnes par recherche
                filtered_columns = columns
                if column_search:
                    filtered_columns = [col for col in columns if column_search.lower() in col.lower()]
                
                # Afficher les checkboxes en 2 colonnes
                checkbox_cols = st.columns(2)
                for idx, column in enumerate(filtered_columns):
                    with checkbox_cols[idx % 2]:
                        is_checked = column in st.session_state.selected_columns
                        if st.checkbox(
                            column,
                            value=is_checked,
                            key=f"col_{category}_{idx}"
                        ):
                            if not is_checked:
                                st.session_state.selected_columns.append(column)
                        else:
                            if is_checked:
                                st.session_state.selected_columns.remove(column)

# ============================================
# PANNEAU D'ACTIONS EN BAS (FIXE)
# ============================================
if st.session_state.selected_report or len(st.session_state.selected_columns) > 0:
    st.markdown("---")
    
    action_col1, action_col2, action_col3, action_col4 = st.columns([2, 1, 1, 1])
    
    with action_col1:
        if st.session_state.selected_report:
            st.markdown(f"""
            **Rapport sélectionné:** {st.session_state.selected_report['name']}  
            _{len(st.session_state.selected_report['columns'])} colonnes_
            """)
        else:
            st.markdown(f"""
            **Rapport personnalisé:** {st.session_state.report_name or 'Sans nom'}  
            _{len(st.session_state.selected_columns)} colonnes sélectionnées_
            """)
    
    with action_col2:
        if st.button("👁️ Prévisualiser", use_container_width=True):
            st.session_state.show_preview = True
    
    with action_col3:
        if st.button("💾 Enregistrer Modèle", use_container_width=True, type="secondary"):
            st.success("✓ Modèle enregistré !")
    
    with action_col4:
        if st.button("📥 Générer Rapport", use_container_width=True, type="primary"):
            st.success("✓ Rapport généré avec succès !")

# ============================================
# MODAL DE PRÉVISUALISATION
# ============================================
if st.session_state.show_preview:
    st.markdown("---")
    st.markdown("## 👁️ Prévisualisation du Rapport")
    
    # Informations du rapport
    preview_cols = st.columns(3)
    with preview_cols[0]:
        st.metric("Période", f"{start_date} → {end_date}")
    with preview_cols[1]:
        st.metric("Véhicules", len(vehicle_filter) if vehicle_filter else "Tous")
    with preview_cols[2]:
        st.metric("Fréquence", frequency)
    
    st.markdown("---")
    
    # Créer un DataFrame de prévisualisation
    if st.session_state.selected_report:
        columns = st.session_state.selected_report['columns'][:6]  # Limiter à 6 colonnes
    else:
        columns = st.session_state.selected_columns[:6]
    
    # Données factices
    preview_data = []
    for i in range(5):
        row = {}
        for col in columns:
            if "Date" in col or "Heure" in col:
                row[col] = datetime.now().strftime("%Y-%m-%d %H:%M")
            elif "km" in col.lower() or "distance" in col.lower():
                row[col] = f"{150 + i*10} km"
            elif "vitesse" in col.lower():
                row[col] = f"{60 + i*5} km/h"
            elif "carburant" in col.lower() or "L" in col:
                row[col] = f"{25 + i*2} L"
            elif "score" in col.lower():
                row[col] = f"{85 + i}/100"
            else:
                row[col] = f"Donnée {i+1}"
        preview_data.append(row)
    
    df_preview = pd.DataFrame(preview_data)
    
    # Afficher le tableau
    st.dataframe(
        df_preview,
        use_container_width=True,
        height=300
    )
    
    st.info("📊 Prévisualisation avec données simulées")
    
    if st.button("✖️ Fermer la prévisualisation", type="secondary"):
        st.session_state.show_preview = False
        st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6b7280; padding: 2rem 0;">
    <strong>Report Builder TRACK/LIVE</strong> - Globo A frique<br>
    Système de gestion de flotte intégré • Version 1.0
</div>
""", unsafe_allow_html=True)
