from datetime import datetime
from datetime import timezone
import uuid

from jose import jwt

from seedgen_core.configuration.settings_loader import settings
from seedgen_core.endpoint.token.seedgen_token_param import SeedGenTokenParam


class SeedGenTokenFactory:

    def create(
        self,
        param: SeedGenTokenParam,
    ) -> str:

        now = datetime.now(timezone.utc)
        expires_at = now + param.expires_in

        payload = {
            "endpoint_context": param.endpoint_context.to_dict(),
            "shared_context": param.shared_context.to_dict(),
            "iat": now,
            "exp": expires_at,
            "jti": str(uuid.uuid4()),
        }

        token = jwt.encode(
            payload,
            settings.SEEDGEN_TOKEN_SECRET_KEY,
            algorithm=settings.SEEDGEN_TOKEN_ALGORITHM,
        )

        return token
