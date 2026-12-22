from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from services.role_service import check_role
from db.database import get_db

bearer = HTTPBearer(auto_error=False)


def require_roles(*allowed_roles):
    def dependency(credentials: HTTPAuthorizationCredentials = Depends(bearer), db=Depends(get_db)):
        if credentials is None:
            raise HTTPException(status_code=401, detail="Not logged in")
        try:
            return check_role(db, credentials.credentials, list(allowed_roles))
        except ValueError as error:
            raise HTTPException(status_code=401, detail=str(error))
        except PermissionError as error:
            raise HTTPException(status_code=403, detail=str(error))
    return dependency