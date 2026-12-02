import base64
import json
import os
from enum import Enum

from cryptography.hazmat.primitives.kdf.argon2 import Argon2id

from Vault import *


class EntryInfo(Enum):
    URL = 0
    PASSWORD = 1
    USERNAME = 2


kdf = Argon2id(length=32, iterations=1, lanes=4, memory_cost=2 ** 21, salt=os.urandom(16))
vault_obj: Vault | None = None


class AuthObject:
    def __init__(self, url, password, username):
        self.url = url
        self.password = password
        self.username = username

    def to_json(self):
        """
        Format is "url, password, username"
        :return: type[dict]
        """
        return [self.url, self.password, self.username]

    @staticmethod
    def from_json(json) -> AuthObject:
        return AuthObject(json[EntryInfo.URL.value], json[EntryInfo.PASSWORD.value], json[EntryInfo.USERNAME.value])


def read_vault(vault_str, key):
    return Vault(key, [AuthObject.from_json(x) for x in json.loads(vault_str)])


def write_vault(file, vault):
    """
    :param file: file
    :param vault: encrypted
    :return:
    """

    with open(file, "w") as f:
        f.write(vault)


def encrypt_vault(file, password):
    global kdf, vault_obj

    # open file in reading mode
    # read entire ContentD
    # check if it"s json
    # if it is, then encript it
    #     save the encripted content to the file
    # if it"s not, do nothing
    with open(file, "r") as f:
        vault = f.read()

    try:
        json_vault = vault

    except json.decoder.JSONDecodeError:
        print("INVALID INPUT")
        return

    vault = base64.urlsafe_b64encode(vault.encode())

    passkey = password.zfill(32)

    with open(file, "wb") as f:
        key = base64.urlsafe_b64encode(passkey if len(passkey) == 32 else passkey[:-(len(passkey) - 32)])
        vault_obj = Vault(key, base64.b64encode(json_vault.encode()), True)
        token = vault_obj.get_data_raw()
        f.write(token)
        print("Vault Written")


def decrypt_file(file, password):
    # Convert the password into a key
    passkey = password.zfill(32)
    passkey = passkey if len(passkey) == 32 else passkey[-32:]
    key = base64.urlsafe_b64encode(passkey.encode())
    vault = Fernet(key).decrypt(open(file, "r").read())

    try:
        # Return the loaded vault
        return read_vault(base64.b64decode(vault).decode(), passkey)

    except BaseException as e:
        return e


def vault_init(file, sites):
    global vault_obj

    """
    Init Vault. Encrypts the file with the given password. This password is then turned into the master password.
    However, it is not stored. That would just be bad security.
    :param file:
    :param vault:
    :return:
    """

    # Read the vault
    obj = [AuthObject(*i) for i in sites]  # list of AuthObj

    with open(file, "w") as fil:
        json.dump([o.to_json() for o in obj], fil)

    # Encrypt the vault
    encrypt_vault(file, input('Enter password: ').encode())

    assert vault_obj is not None


if __name__ == "__main__":
    # Main INIT and READ testing
    # format [[URL, PASSWORD, USERNAME]]
    vault_init("passwords",
               [["undertale.com", "sanstheskeleton", "snasthesnalakon"]])
    print(decrypt_file("passwords", input("PASSWORD: ")))
