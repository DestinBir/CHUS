# TODO — CHUS → ChurchOS Africa

## Court terme (CHUS actuel — bugs et hygiène)

- [ ] Sortir `SECRET_KEY`, `DEBUG`, `EMAIL_HOST_PASSWORD` de `settings.py` vers `.env` via `python-decouple`
- [ ] Supprimer le `except:` nu dans `signup` et les références à `restaurant` (copier-coller d'un autre projet)
- [ ] Remplacer le template inexistant `restau/create.html` et la route `all_user`
- [ ] Mutualiser les 4 générateurs PDF qui partagent 80% de code
- [ ] Refactoriser la vue `home` (200+ lignes de duplication de calculs)
- [ ] Unifier les noms de champs (mélange français/anglais)
- [ ] Ajouter `db.sqlite3` au `.gitignore`

## V1 — Fondations (2 mois)

### Membres

- [ ] Modèle `Member` avec : nom, adresse, téléphone, email, profession, dates de baptême/adhésion, photo
- [ ] Modèle `Family` avec relation parent/enfant
- [ ] Modèle `SpiritualHistory` (baptême, mariage, consécration, départ, décès)
- [ ] Carte de membre avec QR Code unique
- [ ] CRUD membres + recherche/filtres
- [ ] Import/export CSV

### Finances (compléter les 60% manquants)

- [ ] Budget annuel par catégorie avec suivi
- [ ] Engagements financiers (promesses de dons, contributions spéciales)
- [ ] Tableau de bord financier : revenus/dépenses/solde/tendances
- [ ] Rapports avancés (comparatif, cumul annuel, écart budget/réel)

### Architecture

- [ ] Migrer vers MySQL (production)
- [ ] Mettre en place le multi-tenant (une DB, églises isolées)
- [ ] Docker + docker-compose (Nginx, Gunicorn, MySQL, Redis)
- [ ] API REST avec Django REST Framework

## V2 — Vie de l'Église (3 mois)

### Ministères

- [ ] Modèle `Ministry` avec responsable et membres
- [ ] Réunions, budget, rapports par ministère
- [ ] Sous-espaces : Média, Louange, Intercession, Jeunesse, École du Dimanche

### Présences

- [ ] Modèle `Service` (cultes : dimanche, mercredi, vendredi)
- [ ] Pointage par QR Code
- [ ] Statistiques de participation par membre/période

### Événements

- [ ] Gestion : conférences, croisades, retraites
- [ ] Inscription + billetterie
- [ ] QR Code pour pointage

## V3 — Mobile & Paiements (3 mois)

### Mobile Money

- [ ] Intégration M-Pesa, Airtel Money, Orange Money
- [ ] Paiement automatique des dîmes et dons
- [ ] Reçus électroniques

### Application mobile (Flutter)

- [ ] Membre : profil, carte, dons, présence
- [ ] Admin : gestion, notifications, rapports

### Notifications

- [ ] SMS (rappel réunion, culte, cotisation)
- [ ] WhatsApp (envoi groupé)
- [ ] Email (newsletter)

## V4 — IA & Analytics (6 mois)

### Gestion pastorale

- [ ] Visites pastorales (date, motif, compte-rendu)
- [ ] Counseling (rendez-vous, notes privées)
- [ ] Pipeline suivi nouveaux convertis (visiteur → leader)

### Cellules de maison

- [ ] Responsable, membres, localisation
- [ ] Carte géographique interactive

### Ressources

- [ ] Inventaire (micros, caméras, chaises, instruments)
- [ ] Suivi entrée/sortie/maintenance

### Analytics & IA

- [ ] Statistiques : croissance, fidélisation, participation
- [ ] Prédiction : risque d'abandon, baisse des offrandes, fréquentation
- [ ] Assistant IA conversationnel (questions financières, membres inactifs)
- [ ] Reconnaissance faciale pour pointage (future)

## Infrastructure & Ops

- [ ] CI/CD (GitHub Actions)
- [ ] Hébergement cloud (AWS / Hetzner / Google Cloud)
- [ ] Monitoring et logging
- [ ] Sauvegardes automatisées
- [ ] Tests (unitaires, intégration, E2E)

## Modèle économique

- [ ] Abonnements Stripe : Starter (10$/mois), Standard (25$/mois), Premium (50$/mois), Enterprise (sur devis)
- [ ] Espace administrateur multi-églises
