
import os
from pathlib import Path

import firebase_admin
from firebase_admin import auth as firebase_auth
from firebase_admin import credentials
from firebase_admin.exceptions import FirebaseError

from dotenv import load_dotenv
from pwdlib import PasswordHash

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

security = HTTPBearer(auto_error=False)

password_hash = PasswordHash.recommended()


# ==========================================
# 2. FIREBASE ADMIN INITIALIZATION
# ==========================================

def get_firebase_app():

    try:
        return firebase_admin.get_app()

    except ValueError:

        database_url = os.getenv("FIREBASE_DATABASE_URL")
        credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

        options = {}

        if not database_url:
            raise RuntimeError("FIREBASE_DATABASE_URL is missing.")

        options["databaseURL"] = database_url

        if credentials_path:
            key_path = Path(credentials_path)

            if not key_path.is_absolute():
                key_path = PROJECT_ROOT / key_path

            if not key_path.exists():
                raise RuntimeError(
                    "Firebase service account file was not found."
                )

            firebase_credentials = credentials.Certificate(
                str(key_path)
            )

        else:
            # Cloud Run uses its attached service account.
            firebase_credentials = credentials.ApplicationDefault()

        return firebase_admin.initialize_app(
            firebase_credentials,
            options
        )


# ==========================================
# 3. PASSWORD HELPERS
# ==========================================

def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )


# ==========================================
# 4. FIREBASE TOKEN VERIFICATION
# ==========================================

def get_current_user(
    credentials_header: HTTPAuthorizationCredentials = Depends(security)
):

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired Firebase login session.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials_header is None:
        raise credentials_exception

    try:

        app = get_firebase_app()

        decoded_token = firebase_auth.verify_id_token(
            credentials_header.credentials,
            app=app,
            check_revoked=True
        )

        return decoded_token

    except (ValueError, FirebaseError):

        raise credentials_exception

    except Exception as error:

        print(f"Firebase authentication error: {error}")

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firebase authentication is temporarily unavailable."
        )
