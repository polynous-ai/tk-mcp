ARG PYTHON_VERSION=3.12.4

FROM python:${PYTHON_VERSION}-bookworm AS develop

ARG USERNAME=developer
ARG USER_UID=1000
ARG USER_GID=$USER_UID

# install libs
RUN apt update \
    && apt install -y \
    jq \
    less \
    sudo

# install node
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN set -eux  && \
  curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash && \
  export NVM_DIR="$HOME/.nvm" && \
  source "$NVM_DIR/nvm.sh" && \
  nvm install 20 && \
  nvm use 20 && \
  corepack enable && \
  corepack prepare pnpm@latest --activate

# add dev user and add sudo support
RUN groupadd --gid $USER_GID $USERNAME && \
    useradd --uid $USER_UID --gid $USER_GID -m $USERNAME -s /bin/bash && \
    echo $USERNAME ALL=\(root\) NOPASSWD:ALL > /etc/sudoers.d/$USERNAME && \
    chmod 0440 /etc/sudoers.d/$USERNAME

USER $USERNAME

# install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh

RUN echo "export PYTHONPATH=\"$PYTHONPATH:/workspace\"" >> $HOME/.bashrc

WORKDIR /workspace

CMD ["sleep", "infinity"]