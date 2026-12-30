# Bac a sable des projets autonomes : Qwen Code et les outils de developpement. Construit par ouvrir.bat depuis le dossier du projet.
FROM node:22-bookworm-slim AS node
FROM python:3.14-slim
COPY --from=node /usr/local/bin/node /usr/local/bin/
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx
RUN apt-get update && apt-get install -y --no-install-recommends git curl ca-certificates procps libicu-dev \
      build-essential shellcheck sqlite3 jq bc file unzip iptables && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /opt/pwsh && curl -fsSL https://github.com/PowerShell/PowerShell/releases/download/v7.7.1/powershell-7.7.1-linux-x64.tar.gz | tar xz -C /opt/pwsh && chmod 755 /opt/pwsh/pwsh && ln -s /opt/pwsh/pwsh /usr/local/bin/pwsh \
 && pip install --no-cache-dir pytest && npm install -g @qwen-code/qwen-code@0.32.0 && useradd -m -u 1000 -s /bin/bash agent \
 && git config --system safe.directory '*' && git config --system user.name agent && git config --system user.email agent@localhost
COPY bac-a-sable/entree.sh bac-a-sable/controle-fin.sh /usr/local/bin/
COPY bac-a-sable/reglages.json /home/agent/.qwen/settings.json
COPY QWEN.md /home/agent/.qwen/QWEN.md
COPY commands/projet.md commands/verifie.md commands/cherche.md /home/agent/.qwen/commands/
COPY agents /home/agent/.qwen/agents
COPY skills/scripts-shell /home/agent/.qwen/skills/scripts-shell
COPY skills/recherche-web /home/agent/.qwen/skills/recherche-web
RUN sed -i 's/^You run on the user.*/You run alone in a Linux container (bash, Python, Node, PowerShell 7) on the computer of the user, who is away: decide by yourself and do not ask questions. Only the project folder, \/projet, is kept; list what must be installed in its README. The web is reached with the `recherche` tools and `web_fetch`; the local network is closed./' /home/agent/.qwen/QWEN.md && sed -i 's/\r$//' /usr/local/bin/entree.sh /usr/local/bin/controle-fin.sh && chmod 755 /usr/local/bin/*.sh && chown -R agent:agent /home/agent
ENV CLE_LOCALE=local POWERSHELL_TELEMETRY_OPTOUT=1 QWEN_CODE_TRUSTED_WORKSPACE=1
WORKDIR /projet
ENTRYPOINT ["/usr/local/bin/entree.sh"]
