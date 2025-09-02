from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from .. import models, schemas
from ..database import get_db
from ..exceptions import FeedbackNotFoundError

router = APIRouter(tags=["feedback"]) 


# Preview feedback (no DB)
@router.post("/feedback/preview", response_model=schemas.FeedbackPreview)
async def preview_feedback(feedback: schemas.FeedbackCreate):
    return feedback


# Submit feedback
@router.post("/feedback/submit", response_model=schemas.FeedbackOut)
async def submit_feedback(feedback: schemas.FeedbackCreate, db: AsyncSession = Depends(get_db)):
    db_feedback = models.Feedback(
        title=feedback.title,
        client_type=feedback.client_type,
        course_name=feedback.course_name,
        date=feedback.date,
        client_name=feedback.client_name,
        questions=feedback.questions,
        time=feedback.time,
    )
    db.add(db_feedback)
    await db.commit()
    await db.refresh(db_feedback)
    return db_feedback


# Get all feedbacks
@router.get("/feedbacks", response_model=List[schemas.FeedbackOut])
async def get_feedbacks(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Feedback))
    feedbacks = result.scalars().all()
    return feedbacks


# Get feedback by ID
@router.get("/feedbacks/{feedback_id}", response_model=schemas.FeedbackOut)
async def get_feedback(feedback_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Feedback).filter(models.Feedback.id == feedback_id))
    feedback = result.scalars().first()
    if not feedback:
        raise FeedbackNotFoundError(feedback_id)
    return feedback


# Update feedback
@router.put("/feedbacks/{feedback_id}", response_model=schemas.FeedbackOut)
async def update_feedback(feedback_id: int, updated: schemas.FeedbackUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Feedback).filter(models.Feedback.id == feedback_id))
    db_feedback = result.scalars().first()
    if not db_feedback:
        raise FeedbackNotFoundError(feedback_id)

    update_data = updated.model_dump(exclude_unset=True, exclude_none=True)
    for field_name, value in update_data.items():
        setattr(db_feedback, field_name, value)

    await db.commit()
    await db.refresh(db_feedback)
    return db_feedback


# Delete feedback
@router.delete("/feedbacks/{feedback_id}")
async def delete_feedback(feedback_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(models.Feedback).filter(models.Feedback.id == feedback_id))
    db_feedback = result.scalars().first()
    if not db_feedback:
        raise FeedbackNotFoundError(feedback_id)

    await db.delete(db_feedback)
    await db.commit()
    return {"message": f"Feedback with ID {feedback_id} deleted successfully"}
