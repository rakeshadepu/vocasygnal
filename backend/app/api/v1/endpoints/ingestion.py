from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.ingestion.csv_parser import CSVParseError
from app.schemas.ingestion import IngestionResponse
from app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/ingestion", tags=["Job Ingestion"])

MAX_CSV_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post(
    "/csv",
    response_model=IngestionResponse,
    status_code=status.HTTP_200_OK,
)
async def upload_jobs_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> IngestionResponse:
    try:
        if not file.filename or not file.filename.lower().endswith(".csv"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please upload a CSV file.",
            )

        content = await file.read(MAX_CSV_SIZE + 1)

        if len(content) > MAX_CSV_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                detail="CSV file cannot exceed 5 MB.",
            )

        try:
            csv_content = content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="CSV file must use UTF-8 encoding.",
            ) from exc

        try:
            return IngestionService(db).ingest_csv(csv_content)
        except CSVParseError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc

    finally:
        await file.close()
