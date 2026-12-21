# LoginShield

A Flask classroom demo for secure login, failed-login monitoring, temporary blocking and security events. One demo account: `admin`. Three failed attempts from one IP within a 60-second inactivity window trigger a 30-second block. A successful login clears the counter.

## Run locally (macOS)

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python setup_env.py
python app.py
```

Open http://localhost:5000. Sign in as admin with the password you chose when running setup_env.py. It creates an ignored .env file containing a generated secret key and salted password hash (not the plaintext password). Run `python -m pytest -q` for tests. If .env already exists, do not run setup_env.py again.

## Docker

With Docker Desktop running, stop the local Flask server (Ctrl+C) and use:

```bash
docker build -t myapp:v1 .
docker run --rm myapp:v1 ls -a
docker run --rm -p 5000:5000 --env-file .env myapp:v1
```

Open http://localhost:5000. The app listens on 0.0.0.0; run this classroom server only locally.

## Kubernetes

Create a local Kubeadm cluster in Docker Desktop (Week 7 lab). Use the Docker image built above.

```bash
kubectl config use-context docker-desktop
kubectl get nodes
kubectl create secret generic loginshield-secret --from-env-file=.env
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl rollout status deployment/loginshield
kubectl get pods
kubectl get services
kubectl port-forward service/loginshield 5000:5000
```

Stop the Docker container before port-forward (Ctrl+C). Open http://localhost:5000. Use another terminal to delete one Pod by its exact name and watch Kubernetes replace it. If the Secret already exists, use it if it has the correct values; otherwise delete and recreate the demo Secret, then restart the Deployment.

This demonstration is deliberately limited: see SECURITY.md. The Flask development server, HTTP and local SQLite storage are not suitable for production.

## University demonstrations

Use your own GitHub account for your commits. Each partner must make at least five real commits and open pull requests for their work. The other partner reviews and approves each pull request. Do not share account passwords or make commits under your partner's name.

### Protect the main branch

After creating the GitHub repository and pushing the project, open **Settings → Branches** and add a branch protection rule for `main`:

1. Require a pull request before merging.
2. Require one approving review, so the other partner reviews the pull request.
3. Require the `test` status check to pass before merging. This is the pytest job in `.github/workflows/ci.yml`.
4. Do not allow bypassing the rule.

Save the rule. Then try `git push origin main` from your local `main` branch. GitHub should reject the push. Take a screenshot showing the rejected push and the rule for `main`.

### Require pytest to pass

Open a pull request that contains a test which fails. GitHub Actions should show the `test` check as failed, and GitHub should disable the merge button. Take a screenshot of the failed check and blocked merge. Fix the test in a later commit, push the fix to the same pull request, and merge only after the check passes and your partner approves.

### Show the GitHub secret is masked

Run `python setup_env.py` locally if you have not created `.env` yet. In the repository, open **Settings → Secrets and variables → Actions → New repository secret**. Set the name to `SECRET_KEY` and copy the value of `SECRET_KEY` from your ignored local `.env` file into the secret value box. Do not put the value in a source file, screenshot, or commit, and do not share it in chat. The workflow adds this value to GitHub's masking list before printing it. Open the Actions run and check that the demonstration line displays `SECRET_KEY=***`. Take a screenshot of that masked line. If GitHub Actions reports that the secret is missing, check the secret name and that it is configured in this repository.

### Show that the Docker image has no `.env`

From the project folder, build and inspect the image:

```bash
docker build -t myapp:v1 .
docker run --rm myapp:v1 ls -a
```

The first command builds the image and gives it the name `myapp:v1`. The second starts a temporary container, lists its files, and removes the container when the command ends. Check that `.env` is not in the list, then take a screenshot of the command and output. `.dockerignore` also excludes `.env` from the build context.

The expected listing includes `app.py`, `requirements.txt`, `static`, and `templates`, along with `.` and `..`. It should not include `.env`.

### Show Kubernetes replicas and replacement

After the local Kubernetes cluster is ready, apply the Deployment and Service as described above. Check that both Pods are ready:

```bash
kubectl get pods
kubectl get services
```

Take a screenshot showing two ready `loginshield` Pods. Start port forwarding:

```bash
kubectl port-forward service/loginshield 5000:5000
```

Keep this command running and open http://localhost:5000. Take a screenshot of the running port-forward command and the LoginShield page. In another terminal, get the Pod names and delete one exact Pod name:

```bash
kubectl get pods
kubectl delete pod POD_NAME
kubectl get pods
```

Replace `POD_NAME` with the name shown by the first `kubectl get pods` command. The Deployment should create a replacement Pod. Take a screenshot showing the replacement Pod becoming ready. Do not type `POD_NAME` literally.
