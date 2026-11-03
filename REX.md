# Dossier REX - Mise en place DevOps de Weeb

## Introduction

Ce dossier présente l'avancement DevOps réalisé sur le backend de l'application
Weeb. L'application est un backend Django utilisant Django REST Framework. Elle
gère des comptes utilisateurs avec authentification JWT ainsi que des articles
de blog.

Le périmètre décrit ici correspond uniquement aux travaux effectivement
réalisés : ajout de tests, containerisation Docker et mise en place d'une
intégration continue avec GitHub Actions. Le déploiement public, le monitoring
et le déploiement continu ne sont pas encore réalisés.

## 1. Situation initiale

Au début du travail, l'application fonctionnait localement avec le serveur de
développement Django et une base SQLite. Le projet comportait les applications
`accounts` et `blog`.

Les principales fonctionnalités existantes étaient :

- inscription d'un utilisateur ;
- connexion avec des tokens JWT ;
- réinitialisation du mot de passe ;
- création et consultation d'articles ;
- gestion du statut publié ou non publié d'un article.

Les principales limites étaient :

- aucun test automatisé réellement exécuté ;
- aucune image Docker ;
- aucun pipeline CI/CD ;
- aucune URL publique ;
- aucun système de monitoring ;
- une configuration encore orientée développement local.

L'objectif DevOps est donc de rendre les vérifications reproductibles et de
préparer l'application à un déploiement fiable.

## 2. Stratégie DevOps

La stratégie retenue est progressive :

1. tester les fonctionnalités principales ;
2. créer une image Docker reproductible ;
3. automatiser les vérifications avec GitHub Actions ;
4. préparer ensuite le déploiement et le monitoring.

Les outils choisis sont :

- **Django REST Framework** pour l'API ;
- **Django Test Framework** et `APITestCase` pour les tests ;
- **Docker** pour isoler l'environnement d'exécution ;
- **Gunicorn** pour servir Django dans le conteneur ;
- **GitHub Actions** pour exécuter automatiquement la CI.

GitHub Actions est adapté car le projet est versionné sur GitHub. Docker permet
de vérifier que l'application peut être reconstruite dans un environnement
indépendant du poste du développeur.

## 3. Tests automatisés

Les tests sont répartis dans :

- `accounts/tests.py` ;
- `blog/tests.py`.

Les tests de l'application `accounts` vérifient :

- qu'une inscription valide crée bien un utilisateur ;
- que le compte créé est inactif en attente de validation ;
- que le mot de passe est correctement enregistré ;
- qu'une adresse email déjà utilisée est refusée.

Les tests de l'application `blog` vérifient :

- qu'un utilisateur non connecté peut consulter les articles publiés ;
- qu'un article non publié n'apparaît pas dans la liste publique ;
- qu'un utilisateur authentifié peut créer un article ;
- que l'article créé est associé au bon auteur.

La commande utilisée est :

```powershell
python manage.py test
```

Cette commande crée une base de test temporaire, exécute les tests puis
supprime cette base. Les tests ne modifient donc pas la base SQLite de
développement.

## 4. Containerisation

Le backend est conteneurisé avec `Dockerfile`.

Le fonctionnement est le suivant :

1. partir d'une image légère `python:3.13-slim` ;
2. définir `/app` comme répertoire de travail ;
3. copier `requirements.txt` ;
4. installer les dépendances Python ;
5. copier le code source ;
6. collecter les fichiers statiques ;
7. exposer le port `8000` ;
8. appliquer les migrations puis lancer Gunicorn.

La commande de démarrage du conteneur est équivalente à :

```text
python manage.py migrate --noinput
gunicorn weeb_backend.wsgi:application --bind 0.0.0.0:8000 --workers 2
```

Le fichier `.dockerignore` exclut les éléments inutiles ou spécifiques à la
machine locale, notamment `.venv`, `.git`, les fichiers Python temporaires et
la base SQLite locale.

Le frontend n'est pas conteneurisé dans ce dépôt, car ce dépôt contient
uniquement le backend. Il pourra être déployé séparément avec une plateforme
adaptée à sa technologie.

## 5. Validation de l'image Docker

L'image est construite avec :

```powershell
docker build -t weeb-backend .
```

Un conteneur est ensuite lancé avec :

```powershell
docker run --name weeb-backend-test -p 8000:8000 weeb-backend
```

L'API est vérifiée avec l'URL :

```text
http://localhost:8000/api/blog/articles/
```

La réponse HTTP obtenue est `200`. Cela confirme que :

- l'image est correctement construite ;
- Gunicorn démarre ;
- les migrations sont exécutées ;
- Django répond dans le conteneur ;
- l'endpoint des articles est accessible.

## 6. Pipeline GitHub Actions

Le workflow se trouve dans `.github/workflows/ci.yml`.

Il se déclenche :

- lors d'un push sur la branche `master` ;
- lors d'une Pull Request.

Le pipeline comporte deux jobs.

### Job 1 : vérification et tests

Ce job :

1. récupère le dépôt ;
2. installe Python 3.13 ;
3. installe les dépendances ;
4. exécute `python manage.py check` ;
5. applique les migrations ;
6. exécute `python manage.py test`.

### Job 2 : build Docker

Le deuxième job dépend du premier grâce à :

```yaml
needs: test
```

Le build Docker ne commence donc que si la configuration Django et les tests
réussissent. Il exécute :

```text
docker build --tag weeb-backend:${{ github.sha }} .
```

Cette organisation évite de construire une image à partir d'un code qui ne
passe pas les tests.

## 7. Déploiement

Le déploiement public n'est pas encore réalisé à ce stade. Aucune URL publique
ne doit donc être annoncée.

La prochaine étape sera de choisir et configurer une plateforme, par exemple
Render, afin d'héberger l'image Docker. Il faudra alors :

- créer le service web ;
- définir les variables d'environnement ;
- configurer une base de données persistante ;
- ajouter un health check ;
- connecter le déploiement au pipeline GitHub Actions.

Les offres gratuites peuvent imposer une mise en veille, des ressources
limitées et une latence au premier appel.

## 8. Monitoring

Le monitoring n'est pas encore implémenté.

La solution prévue est d'ajouter un endpoint `/health/` qui vérifiera que
l'application répond et que la base de données est accessible. Cet endpoint
pourra ensuite être utilisé par la plateforme d'hébergement ou par un service
de surveillance externe.

Les indicateurs envisagés sont :

- disponibilité du service ;
- temps de réponse ;
- erreurs HTTP 5xx ;
- consommation CPU et mémoire ;
- état de la connexion à la base de données.

## 9. Réflexion sur les ressources et l'énergie

La containerisation utilise l'image légère `python:3.13-slim`, ce qui limite la
taille de l'image et le temps de téléchargement. Le nombre de workers Gunicorn
est limité à deux pour rester adapté à une petite application.

Le monitoring devra éviter des vérifications trop fréquentes. Une fréquence
raisonnable permettra de détecter les pannes sans générer de requêtes inutiles.
L'utilisation d'une offre gratuite peut réduire la consommation permanente,
mais la mise en veille peut augmenter le temps de réponse au réveil.

## 10. Indicateurs de qualité

Les indicateurs retenus sont :

- **réussite de la CI** : vérifie que le code respecte les contrôles ;
- **nombre de tests réussis** : mesure la stabilité des fonctionnalités
  principales ;
- **réussite du build Docker** : vérifie que le livrable est reconstructible ;
- **durée du pipeline** : mesure le temps de feedback pour les développeurs ;
- **disponibilité HTTP** : sera utilisée après le déploiement ;
- **taux d'erreurs 5xx** : permettra de détecter les incidents en production.

Ces indicateurs combinent qualité du code, reproductibilité et fonctionnement
réel du service.

## 11. Organisation du projet

Le travail a été réalisé par tranches :

1. audit du dépôt et identification de l'architecture ;
2. ajout et exécution des tests ;
3. création et validation de l'image Docker ;
4. ajout du workflow GitHub Actions.

Cette organisation permet de valider chaque étape avant de commencer la
suivante et limite les modifications difficiles à diagnostiquer.

## 12. Axes d'amélioration

Les prochaines améliorations sont :

- déployer le backend sur Render ou une plateforme équivalente ;
- utiliser PostgreSQL en production au lieu de SQLite ;
- ajouter un endpoint de santé ;
- connecter un outil de monitoring et d'alerte ;
- ajouter une couverture de tests mesurée ;
- ajouter un scan de sécurité des dépendances ;
- ajouter un scan de l'image Docker ;
- séparer éventuellement les migrations du démarrage de l'application ;
- déployer le frontend et configurer précisément le CORS.

## 13. Retour d'expérience

Cette première partie du travail a permis de comprendre la différence entre le
code applicatif et son cycle de livraison. Les tests vérifient les parcours
fonctionnels principaux. Docker garantit que le backend peut être exécuté dans
un environnement standardisé. GitHub Actions automatise les contrôles afin
qu'une modification soit vérifiée avant d'être considérée comme livrable.

La solution reste incomplète tant que le backend n'est pas accessible sur une
URL publique et qu'aucun système d'alerte n'est configuré. Le prochain enjeu
sera donc de passer de l'intégration continue au déploiement continu, puis
d'observer le comportement de l'application en ligne.
