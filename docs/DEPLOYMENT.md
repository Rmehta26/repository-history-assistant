# Deployment

## 1. Local development on Windows (Podman)

1. **Install** Git for Windows, Podman Desktop and Ollama for Windows.
   - When Podman Desktop asks, let it create a **Podman machine** (WSL 2) with at least 2 CPUs and 4 GB RAM.
   - In Podman Desktop → Settings → Extensions, enable **Compose**. It installs a compose provider so `podman compose` works.
2. **Pull the Ollama models** in PowerShell. Ollama listens on `localhost:11434`; containers reach it as `host.containers.internal`.
   ```powershell
   ollama pull nomic-embed-text
   ollama pull llama3.2:1b
   ```
3. **Configure**: `Copy-Item .env.example .env`, then set at least:
   - `GITHUB_OWNER`, `GITHUB_REPO` and `GITHUB_BRANCH` for the repository to index.
   - `GITHUB_TOKEN`: a fine-grained, read-only token. Optional for public repos, but it raises the API rate limit.
   - For a fast hosted model: `LLM_PROVIDER=openai_compatible`, plus `OPENAI_BASE_URL`, `OPENAI_API_KEY` and `OPENAI_MODEL`. Add `LLM_FALLBACK_PROVIDER=ollama`.
   - `JWT_SECRET`: generate one with `python -c "import secrets;print(secrets.token_urlsafe(48))"`.
4. **Start and index:**
   ```powershell
   podman compose -f compose.yaml -f compose.dev.yaml up -d --build
   podman compose -f compose.yaml -f compose.dev.yaml ps
   podman compose -f compose.yaml -f compose.dev.yaml exec api python -m scripts.index_repo --mode full
   curl http://127.0.0.1:8000/api/health/ready
   ```
5. Open http://127.0.0.1:8000/app.

**Troubleshooting**
* `api` cannot reach Ollama: run `curl http://localhost:11434/api/tags` on Windows. If that works, check `OLLAMA_BASE_URL_CONTAINER` in `.env`.
* Line-ending errors in shell scripts: run `git config --global core.autocrlf input` and re-clone. `.gitattributes` forces LF.
* Logs: `podman compose -f compose.yaml -f compose.dev.yaml logs -f api` (one JSON line per event, with `request_id`).

## 2. Live server (Linux VM + Podman + HTTPS)

**Sizing.** 2–4 vCPU, 4–8 GB RAM, 40 GB disk, Ubuntu 24.04 LTS or Fedora. Generation uses the hosted LLM; the server runs only embeddings (`nomic-embed-text`, CPU). Get current prices from 2–3 providers, plus any student credits, before you buy. Prices changed a lot in 2026.

1. **DNS:** create an A record `rha.your-domain` pointing to the server IP.
2. **Harden the server** as a sudo user:
   ```bash
   sudo apt update && sudo apt -y upgrade && sudo apt -y install podman podman-compose git unattended-upgrades ufw
   sudo adduser --disabled-password deploy && sudo loginctl enable-linger deploy
   sudo ufw allow 22,80,443/tcp && sudo ufw enable
   # rootless Podman may bind 80/443:
   echo 'net.ipv4.ip_unprivileged_port_start=80' | sudo tee /etc/sysctl.d/99-rootless-ports.conf && sudo sysctl --system
   # SSH: key-only login (PasswordAuthentication no in /etc/ssh/sshd_config), then: sudo systemctl restart ssh
   ```
3. **Set up the app** as the `deploy` user:
   ```bash
   git clone https://github.com/<you>/repository-history-assistant.git ~/rha && cd ~/rha
   cp .env.example .env && nano .env
   # set: APP_ENV=production, AUTH_REQUIRED=true, ALLOW_REGISTRATION=false (after creating accounts),
   #      JWT_SECRET, ADMIN_USERNAME/ADMIN_PASSWORD, GITHUB_*, OPENAI_*, GITHUB_WEBHOOK_SECRET, CI_WEBHOOK_SECRET,
   #      DOMAIN=rha.your-domain, API_IMAGE=ghcr.io/<owner>/repository-history-assistant:<sha>
   podman login ghcr.io          # only if the package is private
   podman compose -f compose.yaml -f compose.prod.yaml up -d
   podman compose -f compose.yaml -f compose.prod.yaml exec api python -m scripts.index_repo --mode full
   ```
   Caddy gets the Let's Encrypt certificate automatically on the first HTTPS request.
4. **Start at boot:** `mkdir -p ~/.config/systemd/user && cp deploy/rha.service ~/.config/systemd/user/ && systemctl --user enable --now rha.service`.
5. **Backups:** `crontab -e` → `0 2 * * * /home/deploy/rha/deploy/backup.sh >> /home/deploy/rha/deploy/backups/backup.log 2>&1`.
   **Test a restore once** with `./deploy/restore.sh deploy/backups/<timestamp>` and record the result in CHECKLIST.md.
6. **GitHub webhook** (repository being indexed → Settings → Webhooks):
   - URL: `https://rha.your-domain/api/webhooks/github`
   - Content type: `application/json`
   - Secret: the value of `GITHUB_WEBHOOK_SECRET`
   - Events: *Pushes, Pull requests, Issues, Issue comments*

   Alternatively, or in addition, copy `.github/workflows/kb-update.yml` into that repository and add the `KB_API_URL` and `KB_WEBHOOK_SECRET` secrets.
7. **CI/CD deploy:**
   - `build.yml` pushes `ghcr.io/<owner>/repository-history-assistant:<sha>` on every push to `main`.
   - In the app repo, create the environment **production** with yourself as required reviewer.
   - Add these secrets: `DEPLOY_HOST`, `DEPLOY_USER` (deploy), `DEPLOY_SSH_KEY` (private key of a deploy-only key pair), `DEPLOY_KNOWN_HOSTS` (`ssh-keyscan <host>`) and `DEPLOY_DOMAIN`.
   - Then run **Deploy to live server** with the image tag. `deploy/deploy.sh` rolls back automatically if the new version is not healthy.

## 3. Security checklist for the live server

- [ ] `AUTH_REQUIRED=true`, `ALLOW_REGISTRATION=false` once accounts exist, and a strong `JWT_SECRET`.
- [ ] Only ports 22, 80 and 443 are open. Chroma, Redis and the API are not published, because only Caddy has `ports:`.
- [ ] Webhook secrets are set and the GitHub webhook shows green deliveries.
- [ ] `.env` has permissions 600 and is not committed. The gitleaks job is green.
- [ ] A backup cron job exists and one restore has been tested.
