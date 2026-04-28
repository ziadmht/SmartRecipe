# 🍳 SmartRecipe - Votre Carnet de Recettes Intelligent

**SmartRecipe** est une plateforme web moderne conçue pour transformer la façon dont nous cuisinons au quotidien. Plus qu'un simple site de recettes, il s'agit d'un assistant culinaire qui adapte le contenu aux besoins de santé spécifiques des utilisateurs (diabète, hypertension, sans gluten, etc.).

---

## 🌟 Points Forts du Projet (Différenciateurs)

- **🩺 Focus Santé & Bien-être** : Gestion native de régimes spécifiques (Diabétique, Hypertendu, Sans Gluten, Végétalien).
- **✨ Mur d'Inspiration Éphémère** : Un agrégateur de news culinaires en temps réel qui s'auto-nettoie pour ne garder que le meilleur des tendances actuelles.
- **🛡️ Accès Sécurisé** : Protection rigoureuse des contenus communautaires et des actualités, réservés aux membres connectés.
- **👑 Expérience Premium** : Section dédiée aux régimes personnalisés et aux fonctionnalités avancées.

---

## 🚀 Fonctionnalités Clés

### 📖 Gestion des Recettes
- **Découverte Intelligente** : Filtrage par type (Entrée, Plat, Dessert), catégorie et niveau de difficulté.
- **CRUD Complet** : Création, modification et suppression de recettes avec gestion des images.
- **Favoris & Likes** : Système interactif pour sauvegarder ses pépites culinaires.

### 👥 Communauté & Partage
- **Fil d'Actualité** : Visualisation des dernières créations de la communauté.
- **Profils Publics** : Explorez l'univers culinaire des autres membres (ex: Chef Mario, Santé Passion).

### 📰 Intelligence Informationnelle
- **News Aggregator** : Récupération automatique d'articles depuis *Le Monde Gastronomie* et *Google News*.
- **Nettoyage Automatique** : Système d'archivage après 7 jours pour un flux toujours frais.

---

## 🛠️ Stack Technique

- **Backend** : Django 5.x (Python)
- **Frontend** : Bootstrap 5, Font Awesome, Google Fonts
- **Base de données** : SQLite (Environnement de développement)
- **Traitement d'images** : Pillow
- **Flux de données** : RSS XML Parsing avec `xml.etree.ElementTree`

---

## 💻 Installation et Lancement

1. **Cloner le projet** :
   ```bash
   git clone https://github.com/votre-compte/smartrecipe.git
   cd smartrecipe/smartrecipe_project
   ```

2. **Créer et activer l'environnement virtuel** :
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   ```

3. **Installer les dépendances** :
   ```bash
   pip install -r requirements.txt
   ```

4. **Migrations et Données de démonstration** :
   ```bash
   python manage.py migrate
   python seed_demo_data.py
   ```

5. **Lancer le serveur** :
   ```bash
   python manage.py runserver
   ```
   *Accès : http://127.0.0.1:8000*

---

## 🎓 Contexte du Projet
Ce projet a été réalisé dans le cadre d'un projet académique (EMSI 2026) visant à démontrer la maîtrise du framework Django et la capacité à répondre à des besoins utilisateurs complexes et spécifiques.

---
© 2026 SmartRecipe - Tous droits réservés.
