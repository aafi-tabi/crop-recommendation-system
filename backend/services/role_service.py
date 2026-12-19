from services.token_service import decode_token

    # the main purpose of this file si ensure that the token is valied and not expired by checking that the user is logged by checking it role from token as the logged in user must have the role assigned so their token will also contains it 

def check_role(token, allowed_roles):
    user = decode_token(token)
    if user["role"] not in allowed_roles:
        raise PermissionError("Access denied")
    return user