from pydantic import BaseModel

from app.modules.me.avatar.get._resources.types import AvatarResource
from app.modules.me.avatar.get._resources.types import AvatarUploadPolicy


class MeAvatarResponse(BaseModel):

    resource: AvatarResource

    policies: AvatarUploadPolicy
