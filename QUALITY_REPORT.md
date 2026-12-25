# Rapport d’audit qualité — SmartLogi SDMS

Date de l’audit : 24 décembre 2026  
Branche : `chore/quality-audit`  
Python : 3.13.15

## Résumé exécutif

Les suites unitaires et d’intégration passent après les corrections de qualité : 151 tests réussis. La couverture globale est de 98,96 % et chacun des services dépasse 80 %. Ruff, mypy et Bandit sont propres. L’audit des dépendances déclarées ne signale aucune vulnérabilité connue. Les migrations ont passé `alembic check` et un aller-retour complet sur une base temporaire isolée.

Les points à arbitrer sont principalement une route `/health` publique supplémentaire par rapport à la politique d’accès écrite, la composition de `DATABASE_URL` dans Compose lorsque le mot de passe comporte des caractères réservés, les bornes des paramètres numériques, et le manque de journalisation serveur des `IntegrityError`. Aucun de ces changements de comportement ou de configuration n’a été appliqué.

| Thème | Note / 10 | Motif |
|---|---:|---|
| Style | 9 | Ruff passe; imports et format corrigés. |
| Typage | 9 | mypy passe sur les 64 fichiers de `app`. |
| Architecture | 8 | Couches cohérentes; fournisseur `AuthService` dédupliqué; couplages inter-modules à réduire à terme. |
| Sécurité | 7 | JWT et contrôles de propriété cohérents; route de santé publique, URL Compose fragile et absence de limitation de débit à arbitrer. |
| Données | 8 | État Alembic cohérent et aller-retour réussi; `poids` reste un `float`. |
| Erreurs | 6 | Messages français et statuts métier cohérents; `IntegrityError` n’est pas journalisée et les erreurs ne sont pas documentées dans OpenAPI. |
| Tests | 9 | 151 tests passent; couverture globale 98,96 %, chaque service ≥ 97 %. |
| Docker | 7 | Image non-root et healthcheck PostgreSQL; pas de healthcheck API et URL DB à rendre robuste. |
| Documentation API | 5 | Tags et schémas générés; résumés/descriptions explicites et réponses d’erreur manquants. |

## État de base et vérifications

| Vérification | Résultat |
|---|---|
| Branche et statut Git | Branche initiale `main`, 118 commits en avance sur `origin/main`; seuls `.coverage` et trois `tests/**/__init__.py` non suivis au début. Branche d’audit créée ensuite. |
| Python | `Python 3.13.15`. |
| Tests unitaires avant corrections | 91 passés. |
| Tests d’intégration avant corrections | 53 passés; avertissement Starlette/httpx et avertissement de cache pytest. |
| Couverture finale | 151 passés; total 98,96 %. Services : auth 97 %, chatbot 100 %, clients 100 %, colis 99 %, destinataires 100 %, livreurs 100 %, zones 98 %, service partagé 100 %. |
| Ruff final | `ruff check app tests` passe; `ruff format --check app tests` indique 84 fichiers déjà formatés. `ruff check alembic` relève 51 constats hérités et `ruff format --check alembic` indique 8 fichiers à formater; ils ont été laissés intacts pour respecter l’interdiction de modifier les migrations. |
| mypy final | `Success: no issues found in 64 source files`. |
| Bandit final | 0 problème, 1 611 lignes analysées. |
| pip-audit | `pip-audit -r requirements.txt` : aucune vulnérabilité connue. |
| Vulture | Avertissements restants principalement dus aux routes FastAPI et aux champs/validateurs Pydantic enregistrés dynamiquement. La méthode de repository réellement inutilisée a été retirée. |
| `alembic heads` | `82693dff9142 (head)`. |
| `alembic current` | `82693dff9142 (head)`. |
| `alembic check` | Aucune opération de migration à générer. |
| `alembic upgrade head` | Réussi sur la base configurée; elle était déjà à `head`. |
| Upgrade puis downgrade Alembic | Réussis sur une base temporaire vide créée pour l’audit, puis supprimée. Aucune migration existante n’a été changée. |
| `docker compose config --quiet` | Réussi. |
| OpenAPI | Génération via `app.openapi()` réussie; 36 opérations HTTP relevées. |

Les deux avertissements pytest finaux sont : `StarletteDeprecationWarning` concernant l’usage de `httpx` avec `starlette.testclient`, et `PytestCacheWarning` parce que `.pytest_cache` n’est pas inscriptible dans cet environnement. Ils n’affectent pas le résultat des tests.

## Matrice routes et permissions

La colonne « propriétaire » décrit le contrôle de propriété dans le service quand il s’applique. Les opérations du routeur `livreurs` et `clients` sont limitées au gestionnaire. Les routes protégées sans rôle plus précis acceptent tout utilisateur authentifié.

| Méthode | Chemin | Authentification / rôles | Contrôle de propriété |
|---|---|---|---|
| POST | `/auth/register` | Public | — |
| POST | `/auth/login` | Public | — |
| GET | `/auth/me` | Authentifié | Utilisateur rechargé depuis la base |
| POST | `/livreurs` | Gestionnaire | — |
| GET | `/livreurs` | Gestionnaire | — |
| GET | `/livreurs/{livreur_id}` | Gestionnaire | — |
| PATCH | `/livreurs/{livreur_id}` | Gestionnaire | — |
| DELETE | `/livreurs/{livreur_id}` | Gestionnaire | — |
| POST | `/livreurs/{livreur_id}/compte` | Gestionnaire | — |
| POST | `/zones` | Gestionnaire | — |
| GET | `/zones` | Tout utilisateur authentifié | — |
| GET | `/zones/{zone_id}` | Tout utilisateur authentifié | — |
| PATCH | `/zones/{zone_id}` | Gestionnaire | — |
| DELETE | `/zones/{zone_id}` | Gestionnaire | — |
| POST | `/clients` | Gestionnaire | — |
| GET | `/clients` | Gestionnaire | — |
| GET | `/clients/{client_id}` | Gestionnaire | — |
| PATCH | `/clients/{client_id}` | Gestionnaire | — |
| DELETE | `/clients/{client_id}` | Gestionnaire | — |
| POST | `/destinataires` | Gestionnaire ou client expéditeur | Le client crée avec son identifiant comme créateur |
| GET | `/destinataires` | Gestionnaire | — |
| GET | `/destinataires/{destinataire_id}` | Gestionnaire ou client expéditeur | Créateur vérifié pour le client |
| PATCH | `/destinataires/{destinataire_id}` | Gestionnaire | — |
| DELETE | `/destinataires/{destinataire_id}` | Gestionnaire | — |
| POST | `/colis` | Gestionnaire ou client expéditeur | Identifiant client forcé/vérifié; destinataire vérifié |
| GET | `/colis` | Tout utilisateur authentifié | Liste filtrée par client ou livreur |
| GET | `/colis/{colis_id}` | Tout utilisateur authentifié | `get_accessible` vérifie le client/livreur |
| PATCH | `/colis/{colis_id}` | Gestionnaire | — |
| DELETE | `/colis/{colis_id}` | Gestionnaire | — |
| POST | `/colis/{colis_id}/affectation` | Gestionnaire | — |
| PATCH | `/colis/{colis_id}/statut` | Gestionnaire ou livreur | `get_accessible` vérifie le livreur |
| GET | `/colis/{colis_id}/historique` | Tout utilisateur authentifié | `get_accessible` vérifie le client/livreur |
| GET | `/public/colis/{identifiant}/statut` | Public | Lecture de statut public |
| POST | `/chatbot/messages` | Public | — |
| GET | `/health` | Public | Vérifie la base par `SELECT 1` |

Constat : 4 routes publiques sont prévues par les décisions d’architecture, mais `/health` en ajoute une cinquième. Ce point n’a pas été changé car le restreindre modifierait le comportement d’accès.

OpenAPI expose les réponses nominales et `422`; les `401`, `403`, `404`, `409` et `503` ne sont pas documentées explicitement. Les tags sont présents, mais les routes n’ont pas de descriptions/résumés français écrits explicitement.

## Constats détaillés

| ID | Sévérité | Fichier:ligne | Constat | Recommandation | Statut |
|---|---|---|---|---|---|
| Q-01 | Majeur | `app/main.py:41-44` | `/health` est public alors que la politique liste exactement quatre routes publiques. Il exécute une requête DB à chaque appel. | Décider explicitement si le healthcheck est une exception publique; sinon le protéger ou le retirer après accord sur le contrat. | Non corrigé — changement d’accès |
| Q-02 | Majeur | `docker-compose.yml:21` | Le mot de passe est interpolé directement dans une URL DSN. Les caractères réservés URL peuvent casser l’analyse du host ou produire un décalage entre le mot de passe PostgreSQL brut et celui décodé depuis l’URL. | Construire l’URL depuis des composants avec un encodage URL correct tout en transmettant le mot de passe brut à PostgreSQL. Tester aussi sur volume neuf. | Non corrigé — configuration/comportement |
| Q-03 | Mineur | `app/core/pagination.py:18-22`; paramètres `int` des routers | `page` n’a pas de maximum, et les identifiants entiers n’ont pas de borne haute. Des valeurs extrêmes peuvent créer des offsets coûteux ou une erreur de conversion SQL. Les cas extrêmes n’ont pas été exécutés contre PostgreSQL. | Définir des bornes métier et ajouter des tests HTTP pour page/IDs négatifs, très grands et chaînes extrêmes. | Non corrigé — change validation API |
| Q-04 | Mineur | `app/core/exceptions.py:46-50` | Le handler `IntegrityError` répond 409 de façon générique mais ne journalise aucune cause côté serveur. | Ajouter une journalisation structurée et expurgée; ne pas écrire les paramètres SQL/PII bruts. | Non corrigé — sécurité des logs à arbitrer |
| Q-05 | Mineur | `app/modules/*/router.py` (déclarations des routes) | OpenAPI ne documente pas les principales réponses d’erreur et les descriptions/résumés explicites manquent. | Ajouter `summary`, `description` et `responses=` en français sans modifier les codes réels. | Non corrigé — documentation |
| Q-06 | Suggestion | `requirements.txt:11,35-36`; `Dockerfile:10` | `coverage`, `pytest` et `pytest-cov` sont installés dans l’image de production. | Séparer dépendances runtime et `requirements-dev.txt`, puis installer uniquement les runtime dans Docker. | Non corrigé — build/configuration |
| Q-07 | Suggestion | `.env.example:20`; `app/core/config.py:12` | L’exemple laisse `LLM_MODEL` vide alors que le paramètre possède un défaut `customer-support`. Une variable vide fournie par l’environnement peut remplacer ce défaut. | Mettre une valeur d’exemple cohérente ou rendre explicitement les valeurs vides équivalentes à l’absence. | Non corrigé — configuration |
| Q-08 | Suggestion | `app/modules/colis/schemas.py:13`; `app/modules/colis/models.py:33` | `poids` est représenté par `float`. Ce n’est pas une valeur monétaire, mais les flottants peuvent introduire des arrondis binaires. | Choisir la précision métier requise; migrer vers `Decimal` seulement si elle est justifiée, avec migration dédiée et accord. | Recommandation seulement — schéma/API |
| Q-09 | Suggestion | `Dockerfile:1-20`; `docker-compose.yml:10-15` | L’API tourne en utilisateur non-root et PostgreSQL a un healthcheck; le conteneur API n’a pas de healthcheck. | Ajouter un healthcheck API si l’orchestrateur doit distinguer un processus démarré d’une API prête. | Non corrigé — exploitation |
| Q-10 | Suggestion | `app/modules/auth/service.py:46-53`; `app/modules/chatbot/router.py:16-19`; `app/modules/colis/router.py:94-99` | Pas de limitation de débit sur login, chatbot et suivi public. Le login emploie toutefois un hash factice pour limiter la différence temporelle et une erreur uniforme. | Ajouter une limitation au niveau reverse proxy/application selon le déploiement; elle n’a pas été implémentée conformément à la mission. | Non corrigé — exploitation/sécurité |
| Q-11 | Suggestion | `app/modules/chatbot/service.py:8-25`; `app/modules/chatbot/client.py:17-35` | Le client a un délai et gère les erreurs HTTP; le prompt système réduit les inventions, mais une injection dans le texte utilisateur reste possible. | Garder les réponses non autoritatives et ne jamais laisser le LLM décider d’une action métier; évaluer des tests d’injection. | Risque résiduel documenté |
| Q-12 | Suggestion | `app/core/exceptions.py:47-50` | Pas de handler générique journalisé; les erreurs inattendues restent gérées par FastAPI/Uvicorn. | Définir une politique de journalisation/observabilité sans afficher de données sensibles. | Non corrigé |

## Corrections appliquées (catégorie A)

- Ajout de `pyproject.toml` avec la configuration Ruff demandée (Python 3.13, ligne 100 et règles sélectionnées).
- Application de Ruff aux sources et tests : imports triés, corrections automatiques sûres et formatage. Les migrations ont été restaurées à leur contenu initial et restent inchangées.
- Centralisation de `get_auth_service` dans `app/modules/auth/dependencies.py`; les routers auth/livreurs partagent le même fournisseur.
- Suppression de `ColisRepository.exists_for_client_and_destinataire`, qui n’avait plus aucun appelant.
- Élargissement de l’annotation de `ClientService.update` au type parent accepté par `PersonneService`, sans changement de validation ou de réponse.
- Ajout de tests unitaires pour clients, livreurs et service partagé; ces trois services sont maintenant couverts à 100 %.
- Ajout des motifs `.coverage` et `.audit-cache/` à `.gitignore`.

## Recommandations non appliquées (catégorie B)

| Recommandation | Effort | Risque |
|---|---:|---|
| Décider le statut d’accès de `/health` | Faible | Moyen : changement de contrat/monitoring |
| Construire une DSN Docker sûre pour les caractères réservés et valider un volume neuf | Moyen | Élevé : risque de perte de connexion si les identifiants du volume existant diffèrent |
| Borner page et IDs et couvrir les extrêmes | Faible | Moyen : changement de validation API |
| Journaliser `IntegrityError` sans paramètres/PII | Faible | Moyen : exposition involontaire de données si mal expurgé |
| Séparer les requirements runtime/dev | Faible | Faible à moyen : modifier le build |
| Documenter les réponses OpenAPI | Faible | Faible |
| Décider une précision `Decimal` pour `poids` | Élevé | Élevé : schéma, migration et contrat API |
| Ajouter rate limiting et healthcheck API | Moyen | Moyen : dépend du déploiement |

## Dette technique restante

- Les limites de taille existent sur plusieurs chaînes/chatbot, mais les IDs et la pagination n’ont pas de borne supérieure.
- `auth.service` dépend de `livreurs.service`, et `destinataires.service` dépend des modèles/rôles auth. Ce couplage est explicite et fonctionnel, mais les frontières peuvent être clarifiées dans une évolution d’architecture.
- Les services ont des tests unitaires sans base pour les chemins couverts; la suite d’intégration utilise PostgreSQL et réinitialise le schéma de sa base `<DATABASE>_test`.
- Le fichier `tests/unit/test_services_simples.py` ne définit actuellement aucun test; les nouveaux tests sont dans `test_services_basics.py`.
- `vulture` ne sait pas inférer les usages dynamiques FastAPI/Pydantic et produit des faux positifs sur les routes, champs de modèles et validateurs.
- Trois fichiers `tests/**/__init__.py` et `.coverage` existaient non suivis à l’état initial; `.coverage` est désormais ignoré, les fichiers init restent non suivis.
- Les migrations n’ont pas été modifiées. L’historique comporte une révision initiale vide (`9fbf5a436eb6`), laissée intacte conformément à la consigne.

## Limites explicites

- `.env` n’a pas été lu, affiché ni commité.
- Les contrôles HTTP de valeurs extrêmes n’ont pas été exécutés contre PostgreSQL; ce risque reste « non vérifié ».
- L’audit n’a pas modifié les schémas, migrations, routes, méthodes HTTP, codes HTTP ni messages d’erreur.
- Aucun README n’a été modifié.

## Seconde passe

Branche de travail : `chore/quality-fixes`. Cette passe applique les décisions autorisées pour Q-01 à Q-07 et Q-09. Aucune migration, aucun schéma de base et aucun `docker-compose.yml` n’ont été modifiés. Les points explicitement interdits restent inchangés.

### Statut des constats

| ID | Statut | Résultat |
|---|---|---|
| Q-01 | Corrigé | Route `/health` retirée; test OpenAPI vérifie les quatre routes publiques et exige OAuth2 pour toute autre opération. |
| Q-02 | Documenté | Le commentaire de `.env.example` restreint les caractères recommandés pour `POSTGRES_PASSWORD`; construction Compose de `DATABASE_URL` inchangée comme demandé. |
| Q-03 | Corrigé | Alias d’identifiants bornés appliqués aux paramètres de routes, requêtes et corps; pagination `page` plafonnée à 100 000; cas extrêmes couverts par les tests d’intégration. |
| Q-04 | Corrigé | `IntegrityError` journalisée sans texte SQL ni valeurs; test vérifie la contrainte présente et la donnée absente. |
| Q-05 | Corrigé | Métadonnées et réponses OpenAPI françaises ajoutées aux opérations, avec exemples de création et test de génération. |
| Q-06 | Corrigé | Dépendances runtime séparées de `requirements-dev.txt`; Dockerfile conserve l’installation des seules dépendances runtime. |
| Q-07 | Corrigé | `env_ignore_empty=True`, test de valeur par défaut pour `LLM_MODEL` vide et exemple `LLM_MODEL=smartlogi`. |
| Q-08 | Non traité volontairement | `poids` reste un `float`; aucune migration ou modification de schéma autorisée. |
| Q-09 | Corrigé | `/health` retirée; aucun healthcheck API ajouté. |
| Q-10 | Non traité volontairement | Pas de limitation de débit ajoutée. |
| Q-11 | Documenté | Le risque d’injection de prompt reste celui décrit dans le constat initial; pas de changement du chatbot autorisé. |
| Q-12 | Non traité volontairement | Aucun handler générique d’exception ajouté. |

### Vérifications seconde passe

| Vérification | Avant cette passe | Après cette passe |
|---|---|---|
| `ruff check .` | Les migrations signalaient 51 constats hérités; sources/tests passaient. | Réussi; `alembic/versions` exclu par configuration, sans modification de migration. |
| `ruff format --check .` | 8 fichiers de migration étaient signalés; sources/tests passaient. | Réussi, 90 fichiers déjà formatés. |
| `mypy app` | Réussi, 64 fichiers. | Réussi, 66 fichiers. |
| `bandit -r app` | 0 problème lors de la première passe. | Réussi sans problème signalé après suppression du faux positif sur l’exemple de mot de passe OpenAPI (B105); Bandit émet des avertissements sur les annotations `nosec` de ce fichier. |
| `pip-audit -r requirements.txt` | Aucune vulnérabilité trouvée lors de la première passe. | Non vérifié pour la seconde passe : l’accès à la cache/temp Windows a été refusé et la connexion au proxy PyPI a échoué. |
| Environnement virtuel neuf | Non effectué à la première passe. | Réussi : installation des dépendances runtime, import de `app.main` avec variables factices, `alembic heads`, installation des dépendances de développement, puis suite complète (171 tests). |
| `pytest` avec couverture | 151 tests; couverture totale 98,96 %. | 171 tests réussis, 2 avertissements; couverture totale 98,96 %. Services : auth 97 %, chatbot 100 %, clients 100 %, colis 99 %, destinataires 100 %, livreurs 100 %, zones 98 %, service partagé 100 %. |
| `alembic check` | Aucune opération à générer. | Réussi : aucune opération de migration détectée. |
| `docker compose config --quiet` | Réussi à la première passe. | Réussi. |
| `docker compose build` | Non exécuté à la première passe. | Non vérifié : le daemon Docker a refusé l’accès au pipe `dockerDesktopLinuxEngine`. |

### OpenAPI

Le document OpenAPI contient **34 opérations**, alors que la cible indiquée dans la mission est **35**. Après suppression de `/health`, les quatre opérations publiques sont :

- `POST /auth/register`
- `POST /auth/login`
- `GET /public/colis/{identifiant}/statut`
- `POST /chatbot/messages`

L’opération manquante par rapport au nombre attendu n’a pas été inventée : aucun routeur existant ne justifie l’ajout d’une route supplémentaire.

### Nouveaux constats découverts

- L’inventaire de routes du dépôt et le schéma OpenAPI généré comptent 34 opérations, pas 35 comme annoncé dans la mission.
- Le fichier `tests/unit/test_services_simples.py` n’était pas vide : il contenait une copie de code de service sans test. Il a été supprimé conformément à la consigne explicite de suppression.
- L’exécution finale pytest conserve les avertissements déjà observés : dépréciation Starlette/httpx et impossibilité d’écrire `.pytest_cache` dans l’environnement.
- L’exécution locale de `pip-audit` et le build Docker sont bloqués par les permissions réseau/système de cette session; leurs résultats finaux sont donc non vérifiés.
