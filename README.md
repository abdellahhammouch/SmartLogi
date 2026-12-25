# SmartLogi SDMS — Smart Delivery Management System

API REST de gestion des livraisons de colis pour **SmartLogi**, société de livraison au Maroc. Elle remplace les fichiers Excel et les registres papier par une application centralisée : gestion des clients, destinataires, livreurs, zones et colis, suivi complet avec historique, authentification par rôles, et chatbot de support client connecté à un LLM.

## Sommaire

1. [Fonctionnalités](#fonctionnalités)
2. [Stack technique](#stack-technique)
3. [Architecture](#architecture)
4. [Configuration](#configuration)
5. [Lancement avec Docker](#lancement-avec-docker)
6. [Lancement en local](#lancement-en-local)
7. [Chatbot et LLM](#chatbot-et-llm)
8. [Authentification et rôles](#authentification-et-rôles)
9. [Référence de l'API](#référence-de-lapi)
10. [Règles métier](#règles-métier)
11. [Tests](#tests)
12. [Qualité du code](#qualité-du-code)
13. [Limites connues](#limites-connues)
14. [Gestion de projet](#gestion-de-projet)
15. [Dépannage](#dépannage)

## Fonctionnalités

- Gestion des **zones**, **livreurs**, **clients expéditeurs**, **destinataires** et **colis**.
- Cycle de vie d'un colis : `créé → collecté → en stock → en transit → livré`, avec transitions strictes.
- **Historique** automatique : une entrée à la création et à chaque changement de statut.
- **Affectation** d'un colis à un livreur de la zone du colis.
- **Preuve de livraison** obligatoire pour passer un colis à « livré ».
- Recherche par mot-clé, **filtres**, **tri** et **pagination**.
- **Authentification JWT** et contrôle d'accès par rôles (RBAC), avec isolation des données.
- **Suivi public** du statut d'un colis, sans compte.
- **Chatbot** de support client (LLM consommé via API REST).
- Documentation interactive **Swagger / OpenAPI**.

## Stack technique

| Domaine | Outils |
|---|---|
| API | FastAPI, Pydantic 2, pydantic-settings |
| Base de données | PostgreSQL, SQLAlchemy 2 (synchrone), Alembic |
| Sécurité | PyJWT (HS256), pwdlib (Argon2) |
| Chatbot | httpx (client asynchrone), LLM servi via API compatible OpenAI (vLLM) |
| Tests | pytest, pytest-cov |
| Qualité | ruff, mypy, bandit |
| Déploiement | Docker, Docker Compose |

## Architecture

Monolithe modulaire par **feature**, avec une approche légère de la Clean Architecture. Chaque module suit la chaîne :

```
Router  →  Service  →  Repository  →  Base de données
```

```
app/
├── main.py                 # application FastAPI, handlers, routers, démarrage
├── core/                   # config, base de données, exceptions, pagination,
│                           # mots de passe, tokens JWT, validation, OpenAPI
├── shared/                 # code commun clients / destinataires
└── modules/
    ├── auth/               # comptes, login, register, JWT, rôles
    ├── zones/
    ├── livreurs/
    ├── clients/
    ├── destinataires/
    ├── colis/              # statuts, historique, recherche, suivi public
    └── chatbot/
alembic/                    # migrations
tests/
├── unit/                   # services avec repositories simulés (mock)
└── integration/            # API complète sur PostgreSQL de test
```

Chaque module contient ses propres `router.py`, `schemas.py`, `models.py`, `repository.py`, `service.py` et `mapper.py` (le module `chatbot` n'a pas de base de données).

### Décisions d'architecture

| Décision | Raison |
|---|---|
| Organisation par feature plutôt que par couche | Tout ce qui concerne un module est au même endroit ; les couches restent à l'intérieur de chaque module. |
| Aucune logique métier dans les routers ni les repositories | Les routers contrôlent les **rôles** ; les services contrôlent les **règles métier** et la **propriété** des ressources. |
| Le service fait le `commit`, le repository seulement `flush` | Une opération métier (par exemple colis + historique) est une seule transaction. |
| Mappers explicites (`mapper.py`) | Conversion modèle ↔ schéma lisible et contrôlée, sans magie. |
| SQLAlchemy synchrone | FastAPI exécute les routes `def` dans un pool de threads ; l'asynchrone n'est utilisé que pour le client LLM, qui attend un service externe. |
| Identifiants entiers + numéro de suivi `SL-XXXXXXXXXX` | Clés simples pour les relations ; identifiant aléatoire pour le public. |
| `PATCH` pour les modifications | Modification partielle, adaptée aux ressources à nombreux champs. |
| Exceptions personnalisées + handlers globaux | Codes HTTP cohérents (404, 409, 422, 403, 401, 503) sans `HTTPException` dans les services. |
| Enums stockées en texte | Migrations plus simples qu'avec les types `ENUM` de PostgreSQL. |

## Configuration

Copier le modèle puis renseigner les valeurs :

```bash
cp .env.example .env        # Windows : copy .env.example .env
```

| Variable | Rôle |
|---|---|
| `DATABASE_URL` | Connexion PostgreSQL pour le lancement local, par exemple `postgresql+psycopg://utilisateur:motdepasse@localhost:5432/smartlogi` |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Base créée par Docker Compose. **Mot de passe : lettres, chiffres, `_` et `-` uniquement** (il est inséré dans l'URL de connexion). |
| `JWT_SECRET_KEY` | Secret de signature des tokens. À générer : `python -c "import secrets; print(secrets.token_urlsafe(64))"` |
| `JWT_ALGORITHM` | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Durée de vie du token (30 par défaut) |
| `FIRST_GESTIONNAIRE_EMAIL`, `FIRST_GESTIONNAIRE_PASSWORD` | Premier compte gestionnaire, créé au démarrage **uniquement s'il n'existe aucun gestionnaire** (mot de passe de 8 caractères minimum) |
| `LLM_API_URL` | URL de base de l'API du LLM en local, par exemple `http://localhost:8001/v1` |
| `LLM_MODEL` | Nom du modèle ou de l'adaptateur LoRA à interroger |
| `LLM_API_KEY` | Clé de l'API du LLM (vide si le serveur n'en exige pas) |
| `DOCKER_LLM_API_URL` | URL du LLM vue depuis le conteneur, `http://host.docker.internal:8001/v1` par défaut |
| `LLM_TIMEOUT_SECONDS` | Optionnelle : délai maximal d'une réponse du LLM (60 par défaut) |

Le fichier `.env` contient des secrets : il est exclu de Git et de l'image Docker. Ne jamais le publier.

## Lancement avec Docker

Prérequis : Docker Desktop (ou Docker Engine avec Compose).

```bash
docker compose up --build
```

Au démarrage du conteneur de l'API, les migrations sont appliquées (`alembic upgrade head`), puis le serveur est lancé et le premier gestionnaire est créé si besoin.

| Ressource | Adresse |
|---|---|
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |

Pour se connecter : bouton **Authorize** de Swagger avec `FIRST_GESTIONNAIRE_EMAIL` et `FIRST_GESTIONNAIRE_PASSWORD`.

```bash
docker compose logs -f api   # suivre les logs de l'API
docker compose down          # arrêter (les données sont conservées dans un volume)
docker compose down -v       # arrêter et effacer la base
```

Si l'API est lancée en local en même temps, l'arrêter d'abord (même port 8000).

## Lancement en local

Prérequis : Python 3.13, PostgreSQL.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
```

Créer la base (dans `psql`, connecté en administrateur) :

```sql
CREATE USER smartlogi WITH PASSWORD 'motdepasse';
CREATE DATABASE smartlogi OWNER smartlogi;
```

Renseigner `.env`, puis appliquer les migrations et lancer l'API :

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

## Chatbot et LLM

Le chatbot (`POST /chatbot/messages`) appelle un LLM déjà déployé via une API REST compatible OpenAI (`/v1/chat/completions`) avec `httpx`. Les messages de la conversation sont envoyés par le client (le serveur ne conserve pas de conversation), limités à 1000 caractères par message et 10 messages d'historique. Un contexte système limite le chatbot aux sujets de livraison.

Exemple avec **vLLM** servant un modèle de base et un adaptateur LoRA (dans WSL2 ou Linux) :

```bash
vllm serve MODELE_DE_BASE \
  --host 0.0.0.0 --port 8001 \
  --enable-lora --max-lora-rank 64 \
  --lora-modules smartlogi=/chemin/vers/adaptateur
```

Dans `.env` : `LLM_API_URL=http://localhost:8001/v1` et `LLM_MODEL=smartlogi` (nom de l'adaptateur). Si le LLM est injoignable ou trop lent, l'API répond **503**.

Avec Docker, le conteneur joint le LLM de la machine via `host.docker.internal` (variable `DOCKER_LLM_API_URL`).

## Authentification et rôles

Authentification par **JWT** (token d'accès de courte durée contenant `sub`, `role` et `exp`), mots de passe hachés avec **Argon2**.

1. `POST /auth/register` : inscription d'un **client expéditeur** (crée son profil et son compte).
2. `POST /auth/login` : formulaire `username` (= l'email) et `password`, renvoie le token.
3. `GET /auth/me` : profil de l'utilisateur connecté.

Dans Swagger, le bouton **Authorize** fait la connexion directement.

Les comptes **livreurs** sont créés par un gestionnaire (`POST /livreurs/{id}/compte`). Le premier gestionnaire vient de la configuration. Le **destinataire** n'a pas de compte : il utilise la route publique de suivi.

| Rôle | Droits |
|---|---|
| `GESTIONNAIRE` | Accès complet : zones, livreurs, clients, destinataires, colis, affectations, comptes livreurs |
| `LIVREUR` | Voit **ses colis assignés**, consulte leur historique, met à jour leur statut |
| `CLIENT_EXPEDITEUR` | Crée des colis **pour lui-même**, voit ses colis, crée des destinataires et relit ceux qu'il a créés, lit les zones |
| Public | Inscription, connexion, statut public d'un colis, chatbot |

Le **rôle** est contrôlé dans les routers (`require_roles(...)`) et la **propriété des ressources** dans les services. Réponses : `401` si non authentifié, `403` si les droits sont insuffisants ou si la ressource appartient à quelqu'un d'autre. L'utilisateur est rechargé depuis la base à chaque requête : un compte désactivé est refusé immédiatement.

## Référence de l'API

34 opérations, toutes détaillées dans Swagger (`/docs`). G = gestionnaire, L = livreur, C = client expéditeur.

| Module | Méthode et route | Accès |
|---|---|---|
| Auth | `POST /auth/register`, `POST /auth/login` | public |
| Auth | `GET /auth/me` | connecté |
| Zones | `GET /zones`, `GET /zones/{id}` | connecté |
| Zones | `POST /zones`, `PATCH /zones/{id}`, `DELETE /zones/{id}` | G |
| Livreurs | `POST`, `GET` (liste), `GET /{id}`, `PATCH /{id}`, `DELETE /{id}` sur `/livreurs` | G |
| Livreurs | `POST /livreurs/{id}/compte` | G |
| Clients | `POST`, `GET` (liste), `GET /{id}`, `PATCH /{id}`, `DELETE /{id}` sur `/clients` | G |
| Destinataires | `POST /destinataires` | G, C |
| Destinataires | `GET /destinataires/{id}` | G, C (ceux qu'il a créés) |
| Destinataires | `GET /destinataires`, `PATCH /{id}`, `DELETE /{id}` | G |
| Colis | `POST /colis` | G, C |
| Colis | `GET /colis`, `GET /colis/{id}`, `GET /colis/{id}/historique` | G (tous), L (assignés), C (les siens) |
| Colis | `PATCH /colis/{id}`, `DELETE /colis/{id}`, `POST /colis/{id}/affectation` | G |
| Colis | `PATCH /colis/{id}/statut` | G, L (colis assignés) |
| Public | `GET /public/colis/{identifiant}/statut` | public |
| Chatbot | `POST /chatbot/messages` | public |

**Listes** : pagination `page` (≥ 1) et `size` (≤ 100), réponse `{items, total, page, size}`. Recherche `q` sur les livreurs, clients, destinataires et colis. Filtres colis : `statut`, `priorite`, `id_zone`, `ville`, `id_livreur`, `id_client_expediteur`. Tri colis : `sort_by` (`date_creation`, `priorite`, `poids`, `statut`, `ville_destination`) et `order` (`asc`, `desc`).

**Route publique** : `GET /public/colis/{identifiant}/statut` accepte l'identifiant numérique du colis ou son numéro de suivi (`SL-…`) et renvoie uniquement le statut, la date de dernière mise à jour et la ville de destination.

## Règles métier

- Statuts : `cree`, `collecte`, `en_stock`, `en_transit`, `livre`, **une seule étape à la fois**, sans retour en arrière. `livre` est un état final.
- Priorités : `basse`, `normale`, `haute`.
- Chaque création de colis et chaque changement de statut ajoutent une entrée d'historique.
- Un colis ne peut être affecté qu'à un livreur **de la zone du colis**. Changer la zone d'un colis retire son livreur.
- Un colis ne passe en transit que s'il a un livreur.
- Un colis passe à `livre` uniquement avec une **preuve de livraison** (champ texte). La base impose aussi cette règle par une contrainte.
- Un colis livré ne peut plus être modifié ni réaffecté.
- Une zone qui a des livreurs ne peut pas être supprimée (`409`).

## Tests

Deux jeux de tests, séparés :

- `tests/unit/` : services, mappers, sécurité (hachage, JWT valide / expiré / falsifié) et machine à états, avec des **repositories simulés** (`unittest.mock`). Aucune base de données nécessaire.
- `tests/integration/` : l'API complète (inscription, connexion, erreurs 401 et 403, isolation des données, cycle de vie des colis, pagination, filtres, accès public, valeurs extrêmes) sur un **PostgreSQL de test**.

Créer une fois la base de test, nommée comme la base principale suivie de `_test` :

```sql
CREATE DATABASE smartlogi_test OWNER smartlogi;
```

```bash
pytest tests/unit
pytest tests/integration
pytest --cov --cov-report=term-missing --cov-report=html   # couverture, rapport dans htmlcov/index.html
```

La couverture des services dépasse **80 %** (le seuil est vérifié). Les tests n'utilisent jamais le vrai LLM : le client est remplacé par un faux.

## Qualité du code

```bash
ruff check .
ruff format --check .
mypy app
bandit -r app
```

Un audit complet est consigné dans [`QUALITY_REPORT.md`](QUALITY_REPORT.md) : constats, corrections appliquées, matrice des routes et permissions, dette restante.

## Limites connues

| Limite | Détail |
|---|---|
| Pas de limitation de débit | La connexion, le chatbot et la route publique de suivi ne limitent pas le nombre de requêtes. En production : proxy inverse ou middleware dédié. |
| Token d'accès seul | Pas de refresh token ni de déconnexion côté serveur (le token expire seul). Un compte désactivé est en revanche refusé immédiatement. |
| Route publique par identifiant | L'identifiant numérique est énumérable ; seules des informations peu sensibles sont exposées (statut, date, ville). Le numéro de suivi est difficile à deviner. |
| Destinataires d'un client | Un client ne relit que les destinataires qu'il a lui-même créés. |
| Inscription | Refusée si un profil client avec le même email existe déjà (créé par un gestionnaire). |
| Gestion des comptes | Pas de route de changement de mot de passe ni de désactivation de compte. Le mot de passe du premier gestionnaire vient de `.env`. |
| Mot de passe PostgreSQL (Docker) | Lettres, chiffres, `_` et `-` uniquement. |
| Poids | Stocké en nombre flottant. |
| Chatbot | Il ne connaît pas l'état d'un colis précis et ne décide d'aucune action métier ; une injection de prompt reste possible. Il dépend d'un LLM externe (`503` s'il est indisponible). |
| Pas de route de santé | `/health` a été retirée volontairement : tout endpoint hors liste publique est protégé. |

## Gestion de projet

- Dépôt GitHub : `https://github.com/abdellahhammouch/SmartLogi.git`
- Tableau Jira : `<à compléter>`
- Branches de travail par fonctionnalité, commits au format conventionnel (`feat:`, `fix:`, `refactor:`, `chore:`, `docs:`, `test:`).

## Dépannage

| Symptôme | Cause probable |
|---|---|
| `ValidationError` au démarrage, champs manquants | `.env` absent, mal nommé (`.env.txt`) ou incomplet |
| Erreur de connexion à la base en local | `DATABASE_URL` incorrecte ou PostgreSQL arrêté |
| Les tests d'intégration ne trouvent pas la base | `smartlogi_test` n'existe pas |
| `401` sur toutes les routes | Token absent ou expiré : se reconnecter avec **Authorize** |
| `503` sur le chatbot | Serveur LLM arrêté ou `LLM_API_URL` incorrecte ; depuis Docker, lancer le serveur LLM avec `--host 0.0.0.0` |
| Le chatbot répond sans l'effet du fine-tuning | `LLM_MODEL` contient le nom du modèle de base au lieu de celui de l'adaptateur |
| Port 8000 occupé | Une API locale tourne déjà : l'arrêter avant `docker compose up` |