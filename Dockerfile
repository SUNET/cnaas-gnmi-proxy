# --- Build stage: install Python dependencies ---
FROM debian:trixie-slim AS builder

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        python3 python3-venv python3-pip && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /build

COPY pyproject.toml .
COPY cnaas_gnmi_proxy/ cnaas_gnmi_proxy/

RUN python3 -m venv /opt/venv && \
    /opt/venv/bin/pip install --no-cache-dir .

# --- Production stage ---
FROM debian:trixie-slim

ARG GNMIC_VERSION=0.44.1

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        python3 \
        nginx \
        curl \
        ca-certificates && \
    rm -rf /var/lib/apt/lists/*

# Install gnmic binary
RUN DPKG_ARCH=$(dpkg --print-architecture) && \
    case "${DPKG_ARCH}" in \
        amd64) GNMIC_ARCH="x86_64" ;; \
        arm64) GNMIC_ARCH="aarch64" ;; \
        armhf) GNMIC_ARCH="armv7" ;; \
        i386)  GNMIC_ARCH="i386" ;; \
        *) echo "Unsupported architecture: ${DPKG_ARCH}" && exit 1 ;; \
    esac && \
    curl -fsSL "https://github.com/openconfig/gnmic/releases/download/v${GNMIC_VERSION}/gnmic_${GNMIC_VERSION}_Linux_${GNMIC_ARCH}.tar.gz" \
    | tar -xz -C /usr/local/bin gnmic && \
    chmod +x /usr/local/bin/gnmic

# Copy Python venv from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy application code
WORKDIR /app
COPY cnaas_gnmi_proxy/ cnaas_gnmi_proxy/

# Configure nginx
RUN rm -f /etc/nginx/sites-enabled/default
COPY nginx.conf /etc/nginx/sites-enabled/cnaas-gnmi-proxy.conf

# Copy and prepare entrypoint
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 80

ENV UVICORN_WORKERS=4
ENV UVICORN_LOG_LEVEL=info

ENTRYPOINT ["/entrypoint.sh"]
