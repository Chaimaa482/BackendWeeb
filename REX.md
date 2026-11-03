# REX - Partie DevOps du backend Weeb

## 1. Situation initiale

Weeb est une API developpee avec Django et Django REST Framework.
Elle contient deux parties principales :

- `accounts` pour les utilisateurs et l'authentification JWT ;
- `blog` pour la gestion des articles.

Au depart, l'application fonctionnait seulement en local avec SQLite.
Les tests n'etaient pas encore automatises et le projet ne possedait pas
d'environnement d'execution reproductible.

## 2. Outils choisis

Les outils utilises sont :

- **Django Test Framework** pour tester l'API ;
- **Docker** pour emballer l'application dans un conteneur ;
- **Gunicorn** pour demarrer Django ;
- **GitHub Actions** pour executer automatiquement les verifications.

Ces outils sont adaptes au projet et permettent de verifier le code avant
sa livraison.

## 3. Tests

Les tests se trouvent dans :

- `accounts/tests.py` ;
- `blog/tests.py`.

Ils verifient notamment :

- la creation d'un utilisateur ;
- le refus d'un email deja utilise ;
- la creation d'un article ;
- l'association d'un article avec son auteur ;
- l'affichage des articles publies ;
- la non-visibilite des articles non publies.

Pour lancer les tests :

```powershell
python manage.py test
```

La commande cree une base temporaire, lance les tests, puis supprime cette
base. La base locale n'est donc pas modifiee.

## 4. Docker

Le fichier `Dockerfile` permet de creer une image de l'application.

Il realise les actions suivantes :

1. utilise Python 3.13 ;
2. installe les dependances ;
3. copie le projet ;
4. collecte les fichiers statiques ;
5. applique les migrations ;
6. demarre Django avec Gunicorn sur le port 8000.

Le fichier `.dockerignore` exclut les fichiers inutiles comme `.venv`,
`.git`, les fichiers temporaires et la base SQLite locale.

Construire l'image :

```powershell
docker build -t weeb-backend .
```

Demarrer un conteneur :

```powershell
docker run --name weeb-backend-test -p 8000:8000 weeb-backend
```

L'API est ensuite accessible ici :

```text
http://localhost:8000/api/blog/articles/
```

## 5. Validation Docker

La construction de l'image a reussi.
Le conteneur a demarre Gunicorn et a applique les migrations.
L'endpoint des articles a repondu avec le statut HTTP `200`.

Cela confirme que l'application peut etre reconstruite et executee dans un
environnement independant de l'installation locale.

## 6. Pipeline GitHub Actions

Le workflow se trouve dans `.github/workflows/ci.yml`.

Il se lance lors :

- d'un push sur `master` ;
- d'une Pull Request.

Le premier job :

1. installe Python ;
2. installe les dependances ;
3. verifie la configuration Django ;
4. applique les migrations ;
5. lance les tests.

Le deuxieme job construit l'image Docker.
Il depend du premier job, donc l'image n'est construite que si les tests
reussissent.

## 7. Indicateurs de qualite

Les indicateurs principaux sont :

- nombre de tests reussis ;
- reussite de `manage.py check` ;
- reussite du build Docker ;
- temps d'execution du pipeline ;
- absence d'erreurs bloquantes dans les logs.

Ces indicateurs permettent de verifier la qualite du code et la
reproductibilite de l'application.

## 8. Organisation du travail

Le travail a ete realise progressivement :

1. observation de la structure du projet ;
2. ajout des tests ;
3. creation de l'image Docker ;
4. test du conteneur ;
5. creation du workflow GitHub Actions ;
6. validation locale des commandes du pipeline.

Cette methode permet de verifier chaque changement avant de passer au suivant.

## 9. Retour d'experience

Les tests permettent de detecter les erreurs avant la livraison.
Docker permet d'utiliser le meme environnement sur plusieurs machines.
GitHub Actions automatise les verifications apres chaque modification du code.

La principale lecon est qu'un projet DevOps ne consiste pas seulement a
developper une fonctionnalite : il faut aussi pouvoir la tester, la reconstruire
et verifier automatiquement qu'elle fonctionne.
