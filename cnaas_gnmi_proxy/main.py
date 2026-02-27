import asyncio
import json
import re

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator

from cnaas_gnmi_proxy.settings import settings

app = FastAPI(title="CNaaS gNMI Proxy")


class GnmicGetRequest(BaseModel):
    host: str
    path: str

    @field_validator("host")
    @classmethod
    def validate_host(cls, v: str) -> str:
        # Allow hostnames (FQDN) and IPv4 addresses only; reject flags and special characters
        if not re.match(r"^[a-zA-Z0-9._-]+$", v):
            raise ValueError("host must be a valid hostname or IP address")
        if v.startswith("-"):
            raise ValueError("host must not start with a dash")
        return v

    @field_validator("path")
    @classmethod
    def validate_path(cls, v: str) -> str:
        # gNMI paths look like /interfaces/interface[name=eth0] — allow only safe characters
        if not re.match(r"^/[a-zA-Z0-9/_\[\]=.*:-]+$", v):
            raise ValueError("path must be a valid gNMI path starting with /")
        return v


@app.get("/api/v1.0/status/")
async def status():
    return {"status": "ok"}


@app.post("/api/v1.0/gnmic/get/")
async def gnmic_get(request: GnmicGetRequest):
    target = f"{request.host}:{settings.gnmi_port}"
    cmd = [
        "gnmic",
        "-a",
        target,
        "-u",
        settings.gnmi_username,
        "-p",
        settings.gnmi_password,
        "--skip-verify",
        "get",
        "--path",
        request.path,
    ]

    process = None
    try:
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=settings.gnmi_timeout)
    except asyncio.TimeoutError:
        if process:
            process.kill()
            await process.wait()
        raise HTTPException(status_code=504, detail="gnmic command timed out")
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="gnmic binary not found on server")

    if process.returncode != 0:
        raise HTTPException(
            status_code=502,
            detail=f"gnmic exited with code {process.returncode}: {stderr.decode().strip()}",
        )

    try:
        raw = json.loads(stdout.decode())
    except json.JSONDecodeError:
        return {"result": stdout.decode().strip()}

    # Extract the inner values from the gnmic envelope:
    # gnmic returns [{"updates": [{"values": {"path": <data>}}]}]
    result = {}
    if isinstance(raw, list):
        for notification in raw:
            for update in notification.get("updates", []):
                values = update.get("values", {})
                result.update(values)

    return {"result": result}
