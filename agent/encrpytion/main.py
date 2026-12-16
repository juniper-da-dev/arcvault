import base64
import secrets
from contextlib import contextmanager
from os.path import exists
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.mlkem import MLKEM768PrivateKey
from cryptography.hazmat.primitives.serialization import (
    BestAvailableEncryption,
    Encoding,
    PrivateFormat,
)
from Shamir import Shamir


@contextmanager
def buf(data: bytes | None = None, length: int = 32, url_safe: bool = False):
    b = bytearray(data) if data is not None else bytearray(secrets.token_bytes(length)) if url_safe is True else bytearray(bytes(secrets.token_urlsafe(length), 'utf-8'))
    try:
        yield b
    finally:
        b[:] = b'\x00' * len(b)

def init(amnt_of_shares: int=5, required_amnt_of_shares: int=3):
    if exists(Path.cwd().resolve().parents[1] / 'passphrase.pem'):
        raise FileExistsError('Passphrase file already exists')
    if exists(Path.cwd().resolve().parents[1] / '.initialized'):
        raise FileExistsError('System already initialized')

    with open(Path.cwd().resolve().parents[1] / '.initialized', 'x+b') as status_file:
        try:
            status_file.write(b'1')
        except FileExistsError:
            raise FileExistsError('System already initialized')
        finally:
            status_file.close()

    with buf(length=32) as passphrase:
        priv_key = MLKEM768PrivateKey.generate()
        priv_bytes = priv_key.private_bytes(
         encoding=Encoding.PEM,
         format=PrivateFormat.PKCS8,
         encryption_algorithm=BestAvailableEncryption(bytes(passphrase)),
        )
        del priv_key

        passphrase_shares = Shamir(bytes(passphrase), n=amnt_of_shares, k=required_amnt_of_shares, feldman_support=False)
        # try:
        #     path = Path.cwd().resolve().parents[1]
        #     with open(path / 'passphrase.pem', 'x+b') as pass_file:
        #         pass_file.write(priv_bytes)
        #         del priv_bytes
        #         pass_file.close()
        # except FileExistsError:
        #     raise FileExistsError('Passphrase file already exists')

    with buf(length=16, url_safe=True) as root_token:
        root_token = base64.b64encode(root_token).decode('utf-8')

    return passphrase_shares, root_token

if __name__ == '__main__':
    print(init()[0].get_shares())

    # comet.dev