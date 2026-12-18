from Schemas import Schemas
from Models import Models

class Mapper:

    @staticmethod
    def to_model(dto_instance: Schemas.BaseModel, target_model: type[Models.BaseModel]) -> Models.BaseModel:
        data = dto_instance.model_dump(exclude_unset=True, exclude_none=True)
        return target_model(**data)

    @staticmethod
    def to_dto(model_instance: Models.BaseModel, target_dto: type[Schemas.BaseModel]) -> Schemas.BaseModel:
        return target_dto.model_validate(model_instance)
   
