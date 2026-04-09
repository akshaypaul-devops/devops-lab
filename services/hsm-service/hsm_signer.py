import os
import logging
from pkcs11 import lib, ObjectClass, Mechanism, Attribute

logger = logging.getLogger(__name__)

class HSMSigner:
    def __init__(self):
        self.lib_path = os.getenv("PKCS11_LIB_PATH")
        self.pin = os.getenv("HSM_PIN")

    def sign_payment(self, data: bytes) -> bytes:
        try:
            logger.info("Initializing PKCS11 library")

            pkcs11_lib = lib(self.lib_path)
            token = next(pkcs11_lib.get_tokens())

            with token.open(user_pin=self.pin) as session:
                logger.info("Session opened with HSM")

                key = next(session.get_objects({
                    Attribute.CLASS: ObjectClass.PRIVATE_KEY,
                    Attribute.ID: b'\x01'
                }))

                logger.info("Signing data using HSM key")

                signature = key.sign(data, mechanism=Mechanism.RSA_PKCS)

                logger.info("Signature generated successfully")

                return signature

        except Exception as e:
            logger.exception("HSM signing failed")
            raise
