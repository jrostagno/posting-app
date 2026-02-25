from sqlite3 import IntegrityError
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm.session import Session

from src.core.db import get_db
from src.posts.models.author import AuthorORM
from src.posts.models.post import PostORM
from src.posts.schemas import PostCreate, PostResponse, PostUpdate


router = APIRouter(prefix="/posts", tags=["posts"])


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=list[PostResponse],
    description="Get all posts",
)
async def get_posts(db: Session = Depends(get_db)):

    try:
        posts_orm = db.execute(select(PostORM)).scalars().all()
        return [
            PostResponse(
                id=post.id,
                title=post.title,
                content=post.content,
                author_id=post.author_id,
                author_name=post.author.name,
                created_at=post.created_at,
                updated_at=getattr(post, "updated_at", None),
            )
            for post in posts_orm
        ]
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PostResponse)
async def create_post(post: PostCreate, db: Session = Depends(get_db)) -> PostResponse:

    try:
        author = db.execute(
            select(AuthorORM).where(AuthorORM.name == post.author_name)
        ).scalar_one_or_none()

        if author is None:
            author = AuthorORM(name=post.author_name)
            db.add(author)
            db.flush()

        post_orm = PostORM(title=post.title, content=post.content, author_id=author.id)
        db.add(post_orm)
        db.commit()
        db.refresh(post_orm)

        # return PostResponse.model_validate(post_orm)

        return PostResponse(
            id=post_orm.id,
            title=post_orm.title,
            content=post_orm.content,
            author_id=post_orm.author_id,
            author_name=post_orm.author.name,  # <- acá
            created_at=post_orm.created_at,
            updated_at=getattr(post_orm, "updated_at", None),
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Author not found"
        )

    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.put(
    "/{post_id}",
    status_code=status.HTTP_200_OK,
    response_model=PostResponse,
    description="Update a post by id",
)
async def update_post(
    post_id: int, post_update: PostUpdate, db: Session = Depends(get_db)
) -> PostResponse:
    try:
        post_orm = db.get(PostORM, post_id)
        if not post_orm:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
            )

        if post_update.title is not None:
            post_orm.title = post_update.title
        if post_update.content is not None:
            post_orm.content = post_update.content
        if post_update.author_name is not None:
            author = db.execute(
                select(AuthorORM).where(AuthorORM.name == post_update.author_name)
            ).scalar_one_or_none()
            if author is None:
                author = AuthorORM(name=post_update.author_name)
                db.add(author)
                db.flush()
            post_orm.author_id = author.id

        db.commit()
        db.refresh(post_orm)

        return PostResponse(
            id=post_orm.id,
            title=post_orm.title,
            content=post_orm.content,
            author_id=post_orm.author_id,
            author_name=post_orm.author.name,
            created_at=post_orm.created_at,
            updated_at=getattr(post_orm, "updated_at", None),
        )
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )


@router.delete(
    "/{post_id}", status_code=status.HTTP_204_NO_CONTENT, description="Delete a post"
)
async def delete_post(post_id: int, db: Session = Depends(get_db)):

    try:
        post_orm = db.get(PostORM, post_id)
        if not post_orm:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
            )
        db.delete(post_orm)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e)
        )
