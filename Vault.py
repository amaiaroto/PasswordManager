from typing import *

from cryptography.fernet import Fernet


class Vault:
    """
    The vault class
    """

    def __init__(self, key: Any | None = None, data: list | bytes = None,
                 en: bool = True) -> None:
        if data is None:
            data = []

        if en:
            assert key is not None

        self.data: bytes = Fernet(key).encrypt(data) if en else data

    def get_data(self, key: Any) -> bytes:
        return Fernet(key).decrypt(self.data)

    def get_data_raw(self) -> bytes:
        return self.data

