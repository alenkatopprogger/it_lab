from fastapi import FastAPI
import strawberry
from strawberry.fastapi import GraphQLRouter
from typing import List, Optional
import uuid
from datetime import datetime

@strawberry.type
class Like:
    id: str
    user_id: str
    target: str
    created_at: str

likes_db = {}

@strawberry.type
class Query:
    @strawberry.field
    def likes(self) -> List[Like]:
        return list(likes_db.values())
    
    @strawberry.field
    def like(self, id: str) -> Optional[Like]:
        return likes_db.get(id)

@strawberry.type
class Mutation:
    @strawberry.field
    def create_like(self, user_id: str, target: str) -> Like:
        like_id = str(uuid.uuid4())
        created_at = datetime.now().isoformat()
        
        like = Like(
            id=like_id,
            user_id=user_id,
            target=target,
            created_at=created_at
        )
        
        likes_db[like_id] = like
        return like

schema = strawberry.Schema(query=Query, mutation=Mutation)

app = FastAPI()
graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")

@app.get("/")
async def root():
    return {"message": "GraphQL сервер для лайков", "endpoint": "/graphql"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8254)