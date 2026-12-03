# Tennis Stats — première version technique
1. Exécuter quota.sql dans le SQL Editor du projet Supabase existant (tables tennis_* déjà créées).
2. Importer tous les fichiers dans GitHub, y compris .github/workflows/sync.yml. Ne jamais publier les clés.
3. GitHub Settings > Secrets and variables > Actions : SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, RAPIDAPI_KEY. Lancer Tennis sync manuellement dans Actions.
4. Render : Web Service Python gratuit, build `pip install -r requirements.txt`, start `gunicorn app:app`. Ajouter SUPABASE_URL et SUPABASE_SERVICE_ROLE_KEY dans Environment.
5. Modifier frontend/config.js avec l'URL Render réelle. Cloudflare Pages : dépôt tennis-stats, aucun framework, dossier de sortie frontend, pas de commande de build.

Quota atomique de 45 tentatives UTC/jour pour ce projet, hors appels manuels RapidAPI. Le reset fournisseur peut différer. Les appels publics lisent uniquement Supabase. GitHub Actions planifie les synchronisations, sans garantie d'heure exacte. Les limites gratuites des fournisseurs restent à vérifier. Les historiques sont partiels selon quota, couverture et pagination; 5 pages maximum de matchs par synchronisation. Les scores atypiques sont exclus. Les statistiques sont descriptives, pas des probabilités calibrées. Le logo officiel, le Top 10, les H2H et la validation automatique des pronostics ne sont pas inclus dans cette première livraison. Les filtres Challenger/ITF reposent sur le nom du tournoi. L'intégration réelle n'a pas été testée avec les secrets de production.
