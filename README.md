# CHUS — Caisse Hebdomadaire de l'Unité Spirituelle

Système de gestion financière pour églises. Permet d'enregistrer les entrées (offrandes, dîmes, etc.) et sorties (dépenses), de les valider, et de générer des rapports PDF (journalier, hebdomadaire, mensuel, annuel).

## Fonctionnalités

- **Gestion des utilisateurs** — inscription, connexion, profil, changement de mot de passe, réinitialisation par email
- **Gestion des églises** — création et listage des églises
- **Entrées** — enregistrement des recettes avec types (offrandes, dîmes, loyers, etc.) en USD et CDF
- **Sorties** — enregistrement des dépenses (cash power, transport, salaires, etc.) en USD et CDF
- **Validation** — chaque entrée/sortie passe par un statut : *En attente → Valide / Rejeté*
- **Rapports PDF** — génération de rapports journaliers, hebdomadaires, mensuels et annuels avec logo et signature

## Stack technique

- **Django 4.2** — framework web
- **SQLite** — base de données
- **ReportLab** — génération de PDF
- **Pillow** — traitement d'images

## Installation

```bash
git clone <repo-url>
cd CHUS
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Configuration

Les paramètres emails sont dans `main/settings.py`. Pour la production, utilisez des variables d'environnement avec `python-decouple`.

```python
# Exemple .env
SECRET_KEY=votre_cle
EMAIL_HOST_PASSWORD=votre_password
```

## Utilisation

1. Créez un compte superutilisateur : `python manage.py createsuperuser`
2. Connectez-vous sur `/admin` pour créer des églises
3. Les utilisateurs peuvent s'inscrire via `/user/signup`
4. Les entrées et sorties sont gérées depuis `/manager/`
