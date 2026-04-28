from pydantic import BaseModel, EmailStr, GetCoreSchemaHandler, GetJsonSchemaHandler
from pydantic_core import core_schema
from typing import List, Optional, Any
from bson import ObjectId

# Helper for ObjectId validation
class PyObjectId(str):
    @classmethod
    def __get_pydantic_core_schema__(
        cls, _source_type: Any, _handler: GetCoreSchemaHandler
    ) -> core_schema.CoreSchema:
        return core_schema.json_or_python_schema(
            json_schema=core_schema.str_schema(),
            python_schema=core_schema.union_schema([
                core_schema.is_instance_schema(ObjectId),
                core_schema.chain_schema([
                    core_schema.str_schema(),
                    core_schema.no_info_plain_validator_function(cls.validate),
                ])
            ]),
            serialization=core_schema.plain_serializer_function_ser_schema(
                lambda x: str(x),
                when_used="always"
            ),
        )

    @classmethod
    def validate(cls, v: Any) -> ObjectId:
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(
        cls, _core_schema: core_schema.CoreSchema, handler: GetJsonSchemaHandler
    ) -> dict[str, Any]:
        return handler(core_schema.str_schema())


# MongoDB User model
class UserModel(BaseModel):
    id: Optional[PyObjectId] = None
    name: str
    email: EmailStr
    phone: str
    password: str
    gender: Optional[str] = None
    image: Optional[str] = None
    field_of_interests: Optional[List[str]] = []
    friends: Optional[List[str]] = []
    is_deleted: bool = False

    model_config = {
        "arbitrary_types_allowed": True,
        "json_encoders": {ObjectId: str}
    }