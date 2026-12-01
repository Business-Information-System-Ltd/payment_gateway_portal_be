
# import os
# from cryptography.fernet import Fernet

# def get_fernet():
#     key = os.environ.get("BANK_CREDENTIAL_ENCRYPTION_KEY")

#     if not key:
#         raise RuntimeError(
#             "BANK_CREDENTIAL_ENCRYPTION_KEY is not configured"
#         )

#     return Fernet(key.encode())

# # def encrypt_credential(value):
# #     if not value:
# #         raise ValueError("Credential cannot be empty")

# #     return get_fernet().encrypt(
# #         value.encode()
# #     ).decode()

# def decrypt_credential(value):
#     if not value:
#         return ""

#     return get_fernet().decrypt(
#         value.encode()
#     ).decode()

import os
from cryptography.fernet import Fernet
from django.conf import settings

def get_fernet():
    key = getattr(settings, "FERNET_ENCRYPTION_KEY", None)

    if not key:
        raise ValueError("FERNET_ENCRYPTION_KEY is not configured")

    return Fernet(key.encode())

def encrypt_credential(credential):
    if not credential:
        return ""

    fernet = get_fernet()

    encrypted = fernet.encrypt(credential.encode())

    return encrypted.decode()

def decrypt_credential(encrypted_credential):
    if not encrypted_credential:
        return ""

    fernet = get_fernet()

    decrypted = fernet.decrypt(
        encrypted_credential.encode()
    )

    return decrypted.decode()