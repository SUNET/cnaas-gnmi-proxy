# CNaaS gNMI Proxy

A FastAPI-based proxy for gNMI operations.

## Prerequisites

- Python 3.11 or later
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

## Setup

### 1. Create a virtual environment

```bash
uv venv
```

This creates a `.venv` directory in the project root.

### 2. Activate the virtual environment

Linux / macOS:

```bash
source .venv/bin/activate
```

Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
uv pip install -e .
```

To include development dependencies:

```bash
uv pip install -e ".[dev]"
```

## Running the application

```bash
uvicorn cnaas_gnmi_proxy.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`. Interactive API docs are served at `http://127.0.0.1:8000/docs`.

## Docker

### Build the image

```bash
docker build -t cnaas-gnmi-proxy .
```

### Run the container

```bash
docker run -p 80:80 \
  -e GNMI_USERNAME=admin \
  -e GNMI_PASSWORD=secret \
  -e GNMI_PORT=6030 \
  cnaas-gnmi-proxy
```

The container runs nginx on port 80 as a reverse proxy in front of uvicorn.

### Environment variables

| Variable | Description | Default |
|---|---|---|
| `GNMI_USERNAME` | gNMI target username | `admin` |
| `GNMI_PASSWORD` | gNMI target password | `admin` |
| `GNMI_PORT` | gNMI target port | `6030` |
| `UVICORN_WORKERS` | Number of uvicorn worker processes | `4` |
| `UVICORN_LOG_LEVEL` | Log level (`debug`, `info`, `warning`, `error`) | `info` |

### Using an env file

Instead of passing individual `-e` flags, you can use an env file:

```bash
docker run -p 80:80 --env-file .env cnaas-gnmi-proxy
```
