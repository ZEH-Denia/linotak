---
title: Deployment
author: Damian Cugley
tags:
- ooble
- deployment
---

Recipes for deploying an instance of Linotak. This is actually my notes for
deploying Ooble, an instance of Linotak.


## Setting up

XXX


## Updating to new Linotak version

Locally run `git push` to get the latest version to the Git server visible to the
server.

Now on the server (as `root`) use Git to update the code on the server:

```sh
SITE=ooble

cd /home/$SITE/sites/$SITE
git pull
```

```sh
SITE=ooble
cd /home/$SITE/sites/$SITE
poetry sync
```

Refersh the Django-managed parts of the site:

```sh
source /home/$SITE/venv/bin/activate
export $(cat/home/$SITE/etc/production.env)

./manage.py collectstatic
./manage.py migrate
```

Now to restart the Gunicorn and Celery services:

```sh
systemctl restart gunicorn@$SITE.service
systemctl restart celery@$SITE.service
```

Should not normally be necessary to restart Nginx.
