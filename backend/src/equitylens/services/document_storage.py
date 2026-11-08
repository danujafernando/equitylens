import hashlib
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

CHUNK_SIZE = 1024 * 1024 #1MB

async def save_pdf(
    upload: UploadFile,
    company_id: int,
    storage_dir: Path,
    max_size_mb: int,
) -> dict:
    """
    Validate and save an uploaded PDF.

    Returns the relative storage path, file size and SHA-256 hash.
    """

    max_size_bytes  = max_size_mb * 1024 * 1024

    upload_dir = storage_dir / "uploads" / str(company_id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid4().hex}.pdf"
    destination = upload_dir / filename

    sha256 = hashlib.sha256()
    file_size = 0
    first_chunk = True

    try:
        with destination.open("wb") as output:
            while chunk := await upload.read(CHUNK_SIZE):
                if first_chunk:
                    if not chunk.startswith(b"%PDF-"):
                        raise ValueError("The uploaded file is not a valid PDF.")
                    first_chunk = False

                file_size += len(chunk)

                if file_size > max_size_bytes:
                    raise ValueError(
                        f"File exceeeds the maximum size of {max_size_mb} MB."
                    )

                sha256.update(chunk)
                output.write(chunk)
        
        if first_chunk:
            raise ValueError("The uploaded file is empty.")

        return {
            "storage_path": str(
                Path("uploads") / str(company_id) / filename
            ),
            "file_size_bytes": file_size,
            "sha256_hash": sha256.hexdigest(),
        }

    except Exception:
        destination.unlink(missing_ok=True)
        raise

    finally:
        await upload.close()