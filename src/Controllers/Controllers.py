from fastapi import APIRouter, Depends, HTTPException

class BaseController:
    def __init__(self, service, create_schema, update_schema, response_schema):
        self.response_schema = response_schema
        self.update_schema = update_schema
        self.service = service
        self.create_schema = create_schema

    def router(self):
        router = APIRouter()

        @router.post('/')
        def create(dto: self.create_schema):
            try:
                return self.service.create(dto, self.response_schema)
            except:
                return HTTPException(status_code=500, detail='Internal Server Error')

        @router.get('/')
        def all():
            try:
                return self.service.all(self.response_schema)
            except:
                return HTTPException(status_code=500, detail='Internal Server Error')

        @router.get('/{id}')
        def find(id: int):
            try:
                return self.service.find(id, self.response_schema)
            except:
                return HTTPException(status_code=500, detail='Internal Server Error')

        @router.patch('/{id}')
        def update(id: int, dto: self.update_schema):
            try:
                return self.service.update(id, dto, self.response_schema)
            except:
                return HTTPException(status_code=500, detail='Internal Server Error')

        @router.delete('/{id}')
        def delete(id: int):
            try:
                return self.service.delete(id)
            except:
                return HTTPException(status_code=500, detail='Internal Server Error')

        return router

    