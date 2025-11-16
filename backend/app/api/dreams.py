"""
API Router per DreamExperiences.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.models.dream_experience import DreamExperience, ExperienceStatus
from app.schemas.dream import (
    DreamRequest,
    DreamResponse,
    DreamListResponse,
    DreamPayload,
)
from app.api.deps import get_current_user, get_user_with_credits
from app.services.experience_composer import experience_composer

router = APIRouter()


@router.post("/generate", response_model=DreamResponse, status_code=status.HTTP_201_CREATED)
async def generate_dream_experience(
    request: DreamRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user_with_credits),
):
    """
    Genera nuova esperienza onirica.

    Richiede crediti attivi o abbonamento.

    - **prompt**: Desiderio onirico (es. "voglio sognare di volare")
    - **duration_seconds**: Durata 120-300 secondi (default 180)
    """
    # Consuma credito
    if not current_user.consume_credit():
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Crediti insufficienti",
        )
    db.commit()

    try:
        # Genera esperienza
        experience = await experience_composer.create_experience(
            db=db,
            user_id=current_user.id,
            prompt=request.prompt,
            duration_seconds=request.duration_seconds,
        )

        return DreamResponse.model_validate(experience)

    except Exception as e:
        # Ripristina credito in caso di errore
        current_user.credits_remaining += 1
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Errore generazione: {str(e)}",
        )


@router.get("/", response_model=DreamListResponse)
async def list_my_experiences(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Lista esperienze dell'utente corrente.

    - **skip**: Offset per paginazione
    - **limit**: Numero massimo risultati
    - **category**: Filtra per categoria (opzionale)
    """
    query = db.query(DreamExperience).filter(
        DreamExperience.user_id == current_user.id
    )

    if category:
        query = query.filter(DreamExperience.category == category)

    total = query.count()

    experiences = (
        query.order_by(DreamExperience.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return DreamListResponse(
        total=total,
        experiences=[DreamResponse.model_validate(exp) for exp in experiences],
    )


@router.get("/{experience_id}", response_model=DreamResponse)
async def get_experience(
    experience_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Ottieni dettagli di una specifica esperienza.
    """
    experience = (
        db.query(DreamExperience)
        .filter(
            DreamExperience.id == experience_id,
            DreamExperience.user_id == current_user.id,
        )
        .first()
    )

    if not experience:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Esperienza non trovata",
        )

    return DreamResponse.model_validate(experience)


@router.get("/{experience_id}/payload", response_model=DreamPayload)
async def get_experience_payload(
    experience_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Ottieni payload completo per rendering frontend.

    Questo endpoint fornisce tutti i dati necessari al frontend
    per renderizzare l'esperienza audio-visiva.
    """
    # Verifica proprietà
    experience = (
        db.query(DreamExperience)
        .filter(
            DreamExperience.id == experience_id,
            DreamExperience.user_id == current_user.id,
        )
        .first()
    )

    if not experience:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Esperienza non trovata",
        )

    if experience.status != ExperienceStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esperienza non ancora pronta",
        )

    # Ottieni payload
    payload = await experience_composer.get_experience_payload(db, experience_id)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Errore recupero payload",
        )

    return payload


@router.delete("/{experience_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_experience(
    experience_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Elimina esperienza.
    """
    experience = (
        db.query(DreamExperience)
        .filter(
            DreamExperience.id == experience_id,
            DreamExperience.user_id == current_user.id,
        )
        .first()
    )

    if not experience:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Esperienza non trovata",
        )

    db.delete(experience)
    db.commit()

    return None


@router.get("/categories/list")
async def list_categories():
    """
    Lista tutte le categorie oniriche disponibili.
    """
    from app.core.config import DREAM_CATEGORIES

    categories = []
    for key, config in DREAM_CATEGORIES.items():
        categories.append(
            {
                "id": key,
                "name": config["name"],
                "description": config["description"],
                "has_content_warning": config.get("content_warning", False),
            }
        )

    return {"categories": categories}
