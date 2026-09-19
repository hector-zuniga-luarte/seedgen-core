from pydantic import BaseModel, Field


class AvatarResource(BaseModel):

    avatar_url: str | None = Field(
        default=None,
        example="/usuarios/1/foto/8c07c1afa215b992",
    )


class AvatarUploadPolicy(BaseModel):

    allowed_extensions: list[str] = Field(
        example=[
            "jpg",
            "jpeg",
            "png",
            "webp",
        ],
    )

    allowed_mime_types: list[str] = Field(
        example=[
            "image/jpeg",
            "image/png",
            "image/webp",
        ],
    )

    max_file_size_bytes: int = Field(
        example=512000,
    )

    min_width: int = Field(
        example=128,
    )

    min_height: int = Field(
        example=128,
    )

    max_width: int = Field(
        example=2048,
    )

    max_height: int = Field(
        example=2048,
    )
