from fastapi import HTTPException
from starlette.responses import JSONResponse

class ResumeProcessingError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=400, detail=detail)

class JobProcessingError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=400, detail=detail)

class AnalysisError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=500, detail=detail)