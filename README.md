# SmartLogi

## Configuration

Copiez `.env.example` vers `.env`, renseignez `DATABASE_URL` et un `JWT_SECRET_KEY`
long et aléatoire, puis configurez `LLM_API_URL`, `LLM_MODEL` et `LLM_API_KEY`
selon le serveur vLLM utilisé. Les variables `FIRST_GESTIONNAIRE_EMAIL` et
`FIRST_GESTIONNAIRE_PASSWORD` créent le premier compte gestionnaire au démarrage
si elles sont renseignées et qu'aucun gestionnaire n'existe. Ne commitez pas `.env`.

Le chatbot (`POST /chatbot/messages`) et le suivi public
(`GET /public/colis/{identifiant}/statut`) sont accessibles sans authentification.
L'identifiant public accepte l'id numérique ou le numéro de suivi. Ces deux routes
n'ont pas encore de limite de fréquence des requêtes ; les ids numériques sont
séquentiels et peuvent donc être parcourus.
