"""Snowflake 접속 (무인 실행용 서비스 계정 · 키페어 JWT).

비밀값은 이 프로젝트에 복사하지 않는다.
- account · warehouse · 키 경로: Report/HTML_Dashboard/.env 의 SNOWFLAKE_* (무신사와 같은 방식)
- 사용자 · 역할: Musinsa_rank/.env 의 MUSINSA_SF_USER / MUSINSA_SF_ROLE
  (2026-11 기준 ORG_MLB_AX 쓰기 역할 S_RW_ORG_MLB_AX 를 가진 서비스 계정)
- hub/.env 에 TMD_SF_USER / TMD_SF_ROLE / TMD_SF_P8_PATH 를 두면 그 값이 우선
"""
import os
from pathlib import Path

F = Path(__file__).resolve().parents[2]          # FNF_DATA
HUB = Path(__file__).resolve().parent
DATABASE, SCHEMA = "FNF", "ORG_MLB_AX"
SHARED = ("SNOWFLAKE_ACCOUNT", "SNOWFLAKE_WAREHOUSE", "SNOWFLAKE_SVC_USER", "SNOWFLAKE_SVC_ROLE", "SNOWFLAKE_SVC_P8_PATH")


def _load(path, only=None):
    p = Path(path)
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            k = k.strip()
            if only is None or k in only:
                os.environ.setdefault(k, v.strip().strip("'\""))


def settings():
    _load(HUB / ".env")
    _load(F / "Musinsa_rank/.env", only=("MUSINSA_SF_USER", "MUSINSA_SF_ROLE", "MUSINSA_SF_P8_PATH"))
    _load(F / "Report/HTML_Dashboard/.env", only=SHARED)
    e = os.environ.get
    return dict(
        account=e("SNOWFLAKE_ACCOUNT", "").rstrip("."),
        user=e("TMD_SF_USER") or e("MUSINSA_SF_USER") or e("SNOWFLAKE_SVC_USER"),
        role=e("TMD_SF_ROLE") or e("MUSINSA_SF_ROLE") or e("SNOWFLAKE_SVC_ROLE"),
        warehouse=e("SNOWFLAKE_WAREHOUSE"),
        key_path=e("TMD_SF_P8_PATH") or e("MUSINSA_SF_P8_PATH") or e("SNOWFLAKE_SVC_P8_PATH"),
    )


def connect():
    import snowflake.connector
    from cryptography.hazmat.primitives import serialization
    s = settings()
    miss = [k for k, v in s.items() if not v]
    if miss:
        raise RuntimeError(f"Snowflake 설정 없음: {miss}")
    with open(s["key_path"], "rb") as f:
        key = serialization.load_pem_private_key(f.read(), password=None).private_bytes(
            serialization.Encoding.DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    return snowflake.connector.connect(
        account=s["account"], user=s["user"], authenticator="SNOWFLAKE_JWT", private_key=key,
        role=s["role"], warehouse=s["warehouse"], database=DATABASE, schema=SCHEMA,
        login_timeout=30, network_timeout=300)
