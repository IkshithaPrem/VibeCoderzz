from fastapi import UploadFile, HTTPException
from pathlib import Path
import pandas as pd
import aiofiles
import os
from config import settings


class SecureIngestion:
    """Secure file upload and validation handler"""
    
    def __init__(self):
        self.upload_dir = Path("./uploads")
        self.upload_dir.mkdir(exist_ok=True)
    
    async def validate_and_save(self, file: UploadFile) -> Path:
        """
        Validate uploaded file and save temporarily
        
        Returns:
            Path to saved file
        
        Raises:
            HTTPException if validation fails
        """
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower().replace(".", "")
        if file_ext not in settings.allowed_extensions_list:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {settings.ALLOWED_EXTENSIONS}"
            )
        
        # Read file to check size
        content = await file.read()
        file_size_mb = len(content) / (1024 * 1024)
        
        if file_size_mb > settings.MAX_UPLOAD_SIZE_MB:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Max size: {settings.MAX_UPLOAD_SIZE_MB}MB"
            )
        
        # Save temporarily
        temp_path = self.upload_dir / file.filename
        async with aiofiles.open(temp_path, 'wb') as f:
            await f.write(content)
        
        # Validate CSV structure
        try:
            df = pd.read_csv(temp_path)
            if len(df) == 0:
                raise HTTPException(status_code=400, detail="CSV file is empty")
            if len(df.columns) == 0:
                raise HTTPException(status_code=400, detail="CSV has no columns")
        except pd.errors.EmptyDataError:
            raise HTTPException(status_code=400, detail="CSV file is empty or corrupted")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid CSV format: {str(e)}")
        
        return temp_path
    
    def load_dataframe(self, file_path: Path) -> pd.DataFrame:
        """Load CSV into DataFrame"""
        try:
            df = pd.read_csv(file_path)
            return df
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error loading CSV: {str(e)}")
    
    def cleanup_temp_file(self, file_path: Path):
        """Delete temporary file"""
        try:
            if file_path.exists():
                os.remove(file_path)
        except Exception as e:
            print(f"Warning: Failed to delete temp file {file_path}: {e}")
